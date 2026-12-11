"""Pin public release documentation and a header-only CSV archive version check."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from hashlib import sha256
from html import unescape
import json
from pathlib import Path
import re
import subprocess
from urllib.request import Request, urlopen


USDA_CSV = 'https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_foundation_food_csv_2026-10-29.zip'
OLDER_CATALOGUE_ANCHORS = ('Foundation Foods 10/2026 October 2026 (JSON) October 2026 (CSV)',
                           'FoodData_Central_foundation_food_csv_2026-10-29.zip')
SOURCES = {
    'USDA-RELEASE': ('GET', 'https://fdc.nal.usda.gov/download-datasets/', (
        'October 2026 v2 (CSV)', 'An issue with the CSV download was corrected on 11/19/2026',
        'FoodData_Central_foundation_food_csv_2026-10-29.zip',)),
    'USDA-RELEASE-HISTORY': ('GET', 'https://fdc.nal.usda.gov/log/', (
        'November 19, 2026 - FoodData Central Version 16.1',
        'October 29, 2026 - FoodData Central Version 16.0',)),
    'USDA-FOUNDATION': ('GET', 'https://fdc.nal.usda.gov/Foundation_Foods_Documentation/', (
        'specific values associated with each independent sample',
        'FDC_ID number identifies individual samples',
        'sample-to-sample variability was lost', 'Limits of Quantification',)),
    'USDA-CSV': ('HEAD', USDA_CSV, ()),
    'COFID-RELEASE': ('GET', 'https://www.gov.uk/government/publications/composition-of-foods-integrated-dataset-cofid', (
        'Updated dataset and user guide', '19 March 2021',
        'Composition of Foods Integrated Dataset 2021: user guide',)),
    'COFID-GUIDE': ('GET', 'https://assets.publishing.service.gov.uk/media/60538e66d3bf7f03249bac58/'
                    'McCance_and_Widdowsons_Composition_of_Foods_integrated_dataset_2021.pdf', (
        'Samples analysed were composite samples',
        'values for a specific food code will occur in the same row',
        'A trace value for a nutrient is represented by Tr.',
        'no reliable information on the amount, the value is represented by N.',
        'may be taken from different sources, calculated or estimated from other codes.',)),
}


def capture(source, cache=None):
    key, (method, url, anchors) = source
    req = Request(url, method=method, headers={'User-Agent': 'LifeScience-AI4S public publication review'})
    with urlopen(req, timeout=20) as response:
        if response.status != 200 or response.geturl() != url:
            raise ValueError(f'Fixed document request changed for {key}')
        data_type = response.headers.get_content_type()
        receipt = dict(method=method, url=url, status=response.status, type=data_type,
                       retrieved_at=datetime.now(timezone.utc).isoformat(timespec='seconds'))
        if method == 'HEAD':
            receipt.update(declared_content_length=int(response.headers['Content-Length']),
                           http_last_modified=response.headers['Last-Modified'], etag=response.headers['ETag'],
                           body_read=False, payload_sha256=None)
            return key, receipt
        data = response.read(1_000_001)
        if len(data) > 1_000_000:
            raise ValueError(f'Oversized document for {key}')
        if data_type == 'application/pdf':
            text = subprocess.run(['pdftotext', '-raw', '-', '-'], input=data, capture_output=True, check=True).stdout.decode()
        elif data_type == 'text/html':
            text = unescape(re.sub(r'<[^>]+>', ' ', data.decode(errors='replace')))
        else:
            raise ValueError(f'Unexpected publication media type for {key}')
        normalized = ' '.join(text.split())
        raw = data.decode(errors='replace') if data_type == 'text/html' else ''

        def has_anchors(expected):
            return all(anchor.casefold() in normalized.casefold() or anchor in raw for anchor in expected)

        if key == 'USDA-RELEASE' and not has_anchors(anchors):
            if has_anchors(OLDER_CATALOGUE_ANCHORS) and 'October 2026 v2 (CSV)' not in normalized:
                anchors = OLDER_CATALOGUE_ANCHORS
        if not has_anchors(anchors):
            raise ValueError(f'Publication text anchor changed for {key}')
        if cache is not None:
            (cache / key).write_bytes(data)
        receipt.update(bytes=len(data), metadata_sha256=sha256(data).hexdigest(), anchors=list(anchors))
        return key, receipt


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cache', type=Path, help='existing local directory for the public documents')
    args = parser.parse_args()
    with ThreadPoolExecutor(max_workers=len(SOURCES)) as pool:
        print(json.dumps(dict(pool.map(lambda source: capture(source, args.cache), SOURCES.items())), indent=2))

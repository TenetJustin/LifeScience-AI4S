"""Collect exact BMRB reference metadata and unfollowed HEAD responses."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html.parser import HTMLParser
import json
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


BASELINE = "ba6d353547d67dd23fc73e53667c8ff580265b0b"
BMRB = "https://bmrb.io"
BMRB_MIRROR = "https://bmrb.pdbj.org"
CATALOGUE = "/metabolomics/mol_summary/index.php?id="
DIRECTORIES = "/ftp/pub/bmrb/metabolomics/entry_directories/"
REFERENCES = {"CITRATE": "bmse000076", "GLUCOSE": "bmse000015"}
SOURCES = {
    "BMRB_POLICY": ("GET", BMRB + "/bmrb/mission_statement.shtml"),
    "BMRB_CITATION": ("GET", BMRB + "/bmrb/citation.shtml"),
    "PDB_POLICY": ("GET", "https://www.wwpdb.org/about/usage-policies"),
    "BMRB_ABOUT_PROBE": ("HEAD", BMRB + "/about/"),
}
for substance, accession in REFERENCES.items():
    run = BMRB + DIRECTORIES + accession + "/nmr/set01/1/"
    SOURCES.update({
        substance + "_ENTRY": ("GET", BMRB + CATALOGUE + accession + "&whichTab=0"),
        substance + "_RUN_INDEX": ("GET", run),
        substance + "_PROCESSED_INDEX": ("GET", run + "pdata/"),
        substance + "_PROCESSED_FIRST_INDEX": ("GET", run + "pdata/1/"),
        substance + "_FID_HEAD": ("HEAD", run + "fid"),
        substance + "_PROCESSED_REAL_HEAD": ("HEAD", run + "pdata/1/1r"),
    })
SOURCES["CITRATE_MIRROR_HEAD"] = ("HEAD", SOURCES["CITRATE_FID_HEAD"][1].replace(BMRB, BMRB_MIRROR, 1))

PUBLIC_TEXT_ANCHORS = {
    "BMRB_POLICY": {
        "public_domain_scope": "disseminates (worldwide in the public domain) the important spectral and quantitative data derived from NMR spectroscopic investigations",
        "site_footer_copyright": "Copyright © UConn Health",
    },
    "BMRB_CITATION": {
        "recommended_acknowledgement": "BMRB Acknowledgement Citation",
        "reference_paper_doi": "doi: 10.1093/nar/gkac1050",
    },
    "PDB_POLICY": {
        "pdb_archive_specific_cc0": "Data files contained in the PDB archive are available under the CC0 1.0 Universal",
    },
    "CITRATE_ENTRY": {"published_reference_tag": "bmse000076 - Data", "separate_theory_tag": "bmst000057 - Theory"},
    "GLUCOSE_ENTRY": {"published_reference_tag": "bmse000015 - Data"},
}
HEADERS = ("Content-Type", "Content-Length", "ETag", "Last-Modified", "Location")
MAX_PAGE_BYTES = 110_000


class NoRedirect(HTTPRedirectHandler):
    """Expose redirect status and Location, preserving the exact requested method."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class MetadataPage(HTMLParser):
    def __init__(self, content):
        super().__init__(convert_charrefs=True)
        self.text = []
        self.links = []
        self.feed(content.decode("utf-8", errors="replace"))

    def handle_starttag(self, tag, attrs):
        if tag == "a" and dict(attrs).get("href"):
            self.links.append(dict(attrs)["href"])

    def handle_data(self, data):
        self.text.append(data)


def extract(key, body):
    meta = MetadataPage(body)
    if key in PUBLIC_TEXT_ANCHORS:
        text = " ".join(" ".join(meta.text).split())
        return {"anchor_present": {label: phrase in text for label, phrase in PUBLIC_TEXT_ANCHORS[key].items()}}
    if key.endswith("_RUN_INDEX"):
        wanted = ("fid", "pdata/")
    elif key.endswith("_PROCESSED_FIRST_INDEX"):
        wanted = ("1r", "1i")
    else:
        return {"processed_child_directories": sorted(
            link for link in meta.links if link.endswith("/") and link[:-1].isdigit())}
    return {"selected_direct_links": [link for link in wanted if link in meta.links]}


def fetch(item):
    key, (method, url) = item
    opener = build_opener(NoRedirect())
    request = Request(url, method=method, headers={"User-Agent": "LifeScience-AI4S-public-metadata-research/1.0"})
    try:
        response = opener.open(request, timeout=15)
    except HTTPError as error:
        response = error
    with response:
        row = {
            "id": key, "method": method, "url": url, "status": response.code,
            "effective_url": response.geturl(),
            "headers": {name: response.headers.get(name) for name in HEADERS},
        }
        if method == "GET" and response.code == 200:
            if response.headers.get_content_type() != "text/html":
                raise ValueError(f"Expected an HTML metadata page: {key}")
            content = response.read(MAX_PAGE_BYTES + 1)
            if len(content) > MAX_PAGE_BYTES:
                raise ValueError(f"Catalogue exceeds size limit: {key}")
            row.update({
                "metadata_body_bytes": len(content),
                "metadata_body_sha256": sha256(content).hexdigest(),
                "observed": extract(key, content),
            })
    return row


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=6) as workers:
        rows = list(workers.map(fetch, SOURCES.items()))
    print(json.dumps({
        "baseline": BASELINE,
        "captured_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "automated_redirect_following": False,
        "records": rows,
    }, ensure_ascii=False, indent=2))

"""Collect citation and policy receipts for one previously registered welfare publication."""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from hashlib import sha256
from html import unescape
import json
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener
from zoneinfo import ZoneInfo


LIMIT = 540000
DOI = "10.3389/fanim.2026.1807554"
ARTICLE = "https://www.frontiersin.org/journals/animal-science/articles/" + DOI
TITLE_PHRASE = "Assessing long-term changes in group-level qualitative behavioural assessment in housed dairy cattle"
QUERIES = {
    "W52-DATACITE-BARE": f'relatedIdentifiers.relatedIdentifier:"{DOI}"',
    "W52-DATACITE-URL": f'relatedIdentifiers.relatedIdentifier:"https://doi.org/{DOI}"',
    "W52-DATACITE-TITLE": f'titles.title:"{TITLE_PHRASE}"',
}
SOURCES = {
    "W52-CROSSREF": ("GET", "https://api.crossref.org/works/" + DOI),
    "W52-RESOLVER": ("HEAD", "https://doi.org/" + DOI),
    "W52-ABSTRACT": ("HEAD", ARTICLE + "/abstract"),
    "W52-FULL": ("HEAD", ARTICLE + "/full"),
    "W52-PUBLISHER-POLICY": ("GET", "https://www.frontiersin.org/guidelines/policies-and-publication-ethics"),
    "W52-EUROPE-PMC": ("GET", "https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + urlencode({
        "query": f'DOI:"{DOI}"', "format": "json", "resultType": "lite", "pageSize": 4,
    })),
    **{
        key: ("GET", "https://api.datacite.org/dois?" + urlencode({"query": query, "page[size]": 8}))
        for key, query in QUERIES.items()
    },
}


class WithoutRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def project(key, body):
    if key == "W52-CROSSREF":
        msg = json.loads(body)["message"]
        fields = (
            "DOI", "title", "type", "container-title", "publisher", "published-online", "volume",
            "article-number", "license", "resource", "relation", "update-to", "updated-by",
        )
        return {field: msg.get(field) for field in fields}
    if key in QUERIES:
        reply = json.loads(body)
        return {
            "query": QUERIES[key],
            "hits": reply["meta"]["total"],
            "items": [
                {field: item["attributes"].get(field) for field in ("doi", "titles", "types", "version")}
                for item in reply["data"]
            ],
        }
    if key == "W52-EUROPE-PMC":
        reply = json.loads(body)
        return {
            "hits": reply["hitCount"],
            "items": [
                {field: item.get(field) for field in ("doi", "pubType", "hasSuppl", "firstPublicationDate")}
                for item in reply.get("resultList", {}).get("result", [])
            ],
        }
    normalized = " ".join(unescape(re.sub(r"<[^>]+>", " ", body.decode("utf-8", "replace"))).split()).lower()
    return {
        "article_cc_by": "open access under the cc-by creative commons attribution license" in normalized,
        "data_availability_statements_required": "data availability statements are required for all articles" in normalized,
        "examples_contained_article": "all relevant data is contained within the article" in normalized,
        "examples_restrictions": "restrictions apply to the datasets" in normalized,
        "persistent_identifier_discussed": "persistent identifier" in normalized and "data citation guidelines" in normalized,
    }


def fetch(key):
    method, url = SOURCES[key]
    row = {
        "method": method,
        "url": url,
        "retrieved_at": datetime.now(ZoneInfo("Asia/Shanghai")).isoformat(timespec="seconds"),
        "redirect_followed": False,
    }
    request = Request(url, method=method, headers={
        "User-Agent": "LifeScience-AI4S literature audit",
        "Accept": "text/html" if key == "W52-RESOLVER" else "application/json",
    })
    try:
        with build_opener(WithoutRedirects()).open(request, timeout=11) as response:
            row.update(status=response.status, content_type=response.headers.get("Content-Type"))
            if method == "GET":
                body = response.read(LIMIT + 1)
                if len(body) > LIMIT:
                    row["projection_error"] = "public metadata or policy response exceeded byte bound"
                else:
                    row.update(metadata_bytes=len(body), metadata_sha256=sha256(body).hexdigest())
                    try:
                        row["observed"] = project(key, body)
                    except (KeyError, TypeError, ValueError) as error:
                        row["projection_error"] = str(error)
    except HTTPError as error:
        row.update(status=error.code, location=error.headers.get("Location"),
                   server=error.headers.get("Server"), retry_after=error.headers.get("Retry-After"))
        error.close()
    except (URLError, OSError) as error:
        row.update(status=None, error=str(error))
    return row


def main():
    with ThreadPoolExecutor(max_workers=5) as pool:
        rows = dict(zip(SOURCES, pool.map(fetch, SOURCES), strict=True))
    print(json.dumps(rows, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

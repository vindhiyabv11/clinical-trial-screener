import datetime as dt
import re
import time
import xml.etree.ElementTree as ET

import requests
from langsmith import traceable

import config
from tools.retry import InvalidRequestError, TransientError, with_retry

BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"


@with_retry
def _get(endpoint: str, params: dict) -> requests.Response:
    params = {**params, "tool": "clinical-trial-screener"}
    if config.NCBI_EMAIL:
        params["email"] = config.NCBI_EMAIL
    if config.NCBI_API_KEY:
        params["api_key"] = config.NCBI_API_KEY
    try:
        r = requests.get(BASE + endpoint, params=params, timeout=config.HTTP_TIMEOUT)
    except (requests.Timeout, requests.ConnectionError) as exc:
        raise TransientError(f"PubMed network error: {type(exc).__name__}") from exc
    if r.status_code == 429 or r.status_code >= 500:
        raise TransientError(f"PubMed HTTP {r.status_code}")
    if r.status_code >= 400:
        raise InvalidRequestError(f"PubMed HTTP {r.status_code}: {r.text[:150]}")
    time.sleep(0.4)  # stay under NCBI's 3 requests/second limit
    return r


def _parse(xml_bytes: bytes) -> list[dict]:
    root = ET.fromstring(xml_bytes)
    records = []
    for art in root.findall(".//PubmedArticle"):
        pmid = art.findtext(".//MedlineCitation/PMID")
        title_el = art.find(".//ArticleTitle")
        title = "".join(title_el.itertext()) if title_el is not None else "(no title)"
        parts = []
        for a in art.findall(".//Abstract/AbstractText"):
            text, label = "".join(a.itertext()), a.get("Label")
            parts.append(f"{label}: {text}" if label else text)
        year = art.findtext(".//JournalIssue/PubDate/Year")
        if not year:
            m = re.search(r"\d{4}", art.findtext(".//JournalIssue/PubDate/MedlineDate") or "")
            year = m.group() if m else None
        types = [p.text for p in art.findall(".//PublicationType") if p.text]
        records.append({
            "record_id": f"PMID:{pmid}", "pmid": pmid, "source_type": "pubmed",
            "title": title, "year": int(year) if year else None,
            "publication_types": types, "abstract": " ".join(parts),
            "url": f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
        })
    return records


@traceable(name="pubmed_search", run_type="tool")
def search_pubmed(query: str, max_results: int | None = None) -> list[dict]:
    """Returns [] when nothing is found. Raises TransientError/InvalidRequestError otherwise."""
    r = _get("esearch.fcgi", {
        "db": "pubmed", "term": query, "retmax": max_results or config.PUBMED_MAX_RESULTS,
        "retmode": "json", "sort": "relevance", "datetype": "pdat",
        "mindate": str(config.MIN_YEAR), "maxdate": str(dt.date.today().year),
    })
    try:
        ids = r.json().get("esearchresult", {}).get("idlist", [])
    except ValueError as exc:
        raise InvalidRequestError("PubMed returned invalid JSON") from exc
    if not ids:
        return []
    r = _get("efetch.fcgi", {"db": "pubmed", "id": ",".join(ids), "retmode": "xml"})
    return _parse(r.content)
import requests
import re
from pathlib import Path

UNPAYWALL_API = "https://api.unpaywall.org/v2/"

def extract_doi(text):
    """Extract DOI from text or URL."""
    match = re.search(r'10\.\d{4,9}/[-._;()/:A-Z0-9]+', text, re.IGNORECASE)
    return match.group(0) if match else None

def get_unpaywall_data(doi, email):
    if not doi: return None
    try:
        url = f"{UNPAYWALL_API}{doi}?email={email}"
        headers = {"User-Agent": "OA-Downloader/2.0"}
        r = requests.get(url, headers=headers, timeout=15)
        if r.status_code == 200:
            return r.json()
    except Exception:
        pass
    return None

def get_pdf_url(data):
    """Get direct PDF link from Unpaywall response."""
    if not data or not data.get("is_oa"):
        return None

    best = data.get("best_oa_location", {})
    if best.get("url_for_pdf"):
        return best["url_for_pdf"]

    url = best.get("url", "")
    if url.lower().endswith(".pdf"):
        return url
    return None

def download_pdf(url, save_path):
    try:
        headers = {"User-Agent": "Mozilla/5.0"}
        r = requests.get(url, headers=headers, stream=True, timeout=30)
        if r.status_code == 200:
            with open(save_path, "wb") as f:
                for chunk in r.iter_content(8192):
                    f.write(chunk)
            return True
        return False
    except Exception:
        return False

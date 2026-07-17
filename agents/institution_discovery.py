"""
Germany Residency Network — Step 1
Simple HTML downloader for hospital websites.

Responsibilities (and ONLY these):
- Accept a hospital URL
- Download the raw HTML with requests.Session()
- Save it to data/raw/<domain>.html
- Log progress and errors
- Report success or failure

No parsing, no BeautifulSoup, no extraction, no AI, no CSV/JSON.
"""

import logging
import re
from pathlib import Path
from urllib.parse import urlparse

import requests

# ---------------------------------------------------------------------------
# Config
# ---------------------------------------------------------------------------

RAW_DATA_DIR = Path("data/raw")
REQUEST_TIMEOUT = 10  # seconds

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def get_domain_filename(url: str) -> str:
    """
    Extract a clean filename from a URL's domain.

    Example:
        https://www.uke.de/patienten/  ->  uke.html
    """
    netloc = urlparse(url).netloc or urlparse(f"//{url}").netloc
    netloc = netloc.lower()

    # Strip common prefixes like "www."
    netloc = re.sub(r"^www\.", "", netloc)

    # Use only the first label of the domain (e.g. "uke" from "uke.de")
    domain_root = netloc.split(".")[0]

    # Fallback in case parsing fails
    if not domain_root:
        domain_root = "unknown_domain"

    return f"{domain_root}.html"


def build_session() -> requests.Session:
    """Create a requests.Session with a realistic browser User-Agent."""
    session = requests.Session()
    session.headers.update({
        "User-Agent": USER_AGENT,
        "Accept-Language": "de-DE,de;q=0.9,en-US;q=0.8,en;q=0.7",
    })
    return session


def fetch_html(session: requests.Session, url: str) -> str | None:
    """
    Download HTML content from the given URL.
    Returns the HTML text on success, or None on failure.
    """
    try:
        logger.info(f"Requesting: {url}")
        response = session.get(url, timeout=REQUEST_TIMEOUT)
        response.raise_for_status()
        logger.info(f"Success ({response.status_code}) — {len(response.text)} chars received")
        return response.text

    except requests.exceptions.Timeout:
        logger.error(f"Timeout while requesting {url}")
    except requests.exceptions.ConnectionError:
        logger.error(f"Connection error while requesting {url}")
    except requests.exceptions.HTTPError as e:
        logger.error(f"HTTP error while requesting {url}: {e}")
    except requests.exceptions.RequestException as e:
        logger.error(f"Unexpected request error while requesting {url}: {e}")

    return None


def save_html(html: str, filename: str) -> bool:
    """
    Save HTML content to data/raw/<filename>.
    Returns True on success, False on failure.
    """
    try:
        RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
        filepath = RAW_DATA_DIR / filename

        filepath.write_text(html, encoding="utf-8")
        logger.info(f"Saved HTML to: {filepath}")
        return True

    except OSError as e:
        logger.error(f"Failed to save file '{filename}': {e}")
        return False


# ---------------------------------------------------------------------------
# Main entry point
# ---------------------------------------------------------------------------

def download_hospital_page(url: str) -> bool:
    """
    Full Step 1 pipeline: download a hospital page and save its HTML.
    Returns True on overall success, False on failure.
    """
    if not url.startswith(("http://", "https://")):
        url = f"https://{url}"

    session = build_session()
    html = fetch_html(session, url)

    if html is None:
        logger.error(f"Download failed for {url}")
        return False

    filename = get_domain_filename(url)
    success = save_html(html, filename)

    if success:
        logger.info(f"Step 1 complete for {url} -> {filename}")
    else:
        logger.error(f"Step 1 failed while saving file for {url}")

    return success


if __name__ == "__main__":
    # Simple manual test — replace with any hospital URL
    test_url = "https://www.uke.de"
    result = download_hospital_page(test_url)

    if result:
        print("SUCCESS")
    else:
        print("FAILURE")

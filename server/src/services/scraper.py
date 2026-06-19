"""
Async URL scraper that extracts a product title and image from a web page.

Uses httpx for the HTTP request, BeautifulSoup (lxml) for HTML parsing,
and re for URL pattern matching.
"""

import re

import httpx
from bs4 import BeautifulSoup


# Reasonable browser-like User-Agent to avoid being blocked by most sites
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
)

TIMEOUT = 10.0  # seconds


async def scrape_product(url: str) -> dict:
    """Fetch *url* and return ``{'title': ..., 'image_url': ...}``.

    On any failure (network error, timeout, parse error, status != 2xx)
    the returned dict contains a single key ``'error'`` with a human-
    readable description.
    """
    # --- Basic URL validation -------------------------------------------------
    if not url or not re.match(r"^https?://", url):
        return {"error": f"Invalid or unsupported URL: {url!r}"}

    headers = {"User-Agent": USER_AGENT}

    try:
        async with httpx.AsyncClient(
            follow_redirects=True, timeout=TIMEOUT
        ) as client:
            resp = await client.get(url, headers=headers)
    except httpx.TimeoutException:
        return {"error": f"Request timed out after {TIMEOUT:.0f} s"}
    except httpx.RequestError as exc:
        return {"error": f"Request failed: {exc}"}

    if resp.status_code >= 400:
        return {"error": f"HTTP {resp.status_code}"}

    # --- Parse HTML -----------------------------------------------------------
    try:
        soup = BeautifulSoup(resp.text, "lxml")
    except Exception as exc:
        return {"error": f"HTML parse error: {exc}"}

    # --- Extract title (priority: og:title > <title> > first <h1>) ------------
    title: str | None = None

    # 1. og:title meta tag
    og_tag = soup.find("meta", property="og:title")
    if og_tag and og_tag.get("content"):
        title = og_tag["content"].strip()

    # 2. <title> element
    if not title:
        title_tag = soup.find("title")
        if title_tag and title_tag.string:
            title = title_tag.string.strip()

    # 3. First <h1>
    if not title:
        h1_tag = soup.find("h1")
        if h1_tag:
            title = h1_tag.get_text(strip=True)

    # --- Extract image (priority: og:image > first <img>) ---------------------
    image_url: str | None = None

    # 1. og:image meta tag
    og_img = soup.find("meta", property="og:image")
    if og_img and og_img.get("content"):
        image_url = og_img["content"].strip()
        # Make relative URLs absolute (naive approach – works for most sites)
        if image_url and not image_url.startswith(("http://", "https://", "data:")):
            image_url = _absolutize_url(url, image_url)

    # 2. First <img> with a src attribute
    if not image_url:
        for img in soup.find_all("img", src=True):
            src = img["src"].strip()
            if not src:
                continue
            if not src.startswith(("http://", "https://", "data:")):
                src = _absolutize_url(url, src)
            image_url = src
            break

    return {
        "title": title or "",
        "image_url": image_url or "",
    }


def _absolutize_url(base_url: str, candidate: str) -> str:
    """Convert a potentially-relative URL into an absolute one."""
    from urllib.parse import urljoin

    return urljoin(base_url, candidate)

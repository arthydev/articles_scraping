import re
from urllib.parse import urlparse

def clean_url(url: str) -> str:
    """Removes fragments and trailing slashes from URLs."""
    if not url:
        return ""
    parsed = urlparse(url)
    return f"{parsed.scheme}://{parsed.netloc}{parsed.path}".rstrip("/")

def extract_slug(url: str) -> str:
    """Extracts the slug from a URL."""
    cleaned = clean_url(url)
    if not cleaned:
        return ""
    parts = cleaned.split("/")
    return parts[-1] if parts else ""

def safe_filename(name: str) -> str:
    """Converts a string to a safe filename."""
    return re.sub(r'[^\w\-_\.]', '_', name)

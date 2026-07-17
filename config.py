import os
from pathlib import Path

START_URL = "https://meetwillo.app/articles/"
HEADLESS = True
TIMEOUT = 60000  # Playwright timeout in milliseconds
MAX_CONCURRENT_PAGES = 5
OUTPUT_FOLDER = Path("output")
DOWNLOAD_IMAGES = False
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
RETRY_COUNT = 3
SAVE_HTML = True
SAVE_MARKDOWN = False
SAVE_JSON = True

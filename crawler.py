import asyncio
import aiofiles
import orjson
import random
from playwright.async_api import async_playwright, Page, BrowserContext
from typing import List, Set
from logger import logger
from urllib.parse import urljoin
from tqdm.asyncio import tqdm
from playwright_stealth import Stealth

import config
from extractor import Extractor
from storage import Storage
import utils

class Crawler:
    def __init__(self):
        self.storage = Storage()
        self.semaphore = asyncio.Semaphore(config.MAX_CONCURRENT_PAGES)
        self.stats = {
            "total_found": 0,
            "total_extracted": 0,
            "total_ignored": 0,
            "total_errors": 0,
        }

    async def _scroll_to_bottom(self, page: Page):
        """Scrolls to the bottom to trigger infinite scroll or reveal buttons."""
        last_height = await page.evaluate("document.body.scrollHeight")
        while True:
            await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            await page.wait_for_timeout(2000)
            new_height = await page.evaluate("document.body.scrollHeight")
            
            # Click load more if it exists
            load_more = page.locator("text=/load more/i, text=/carregar mais/i")
            if await load_more.count() > 0 and await load_more.first.is_visible():
                await load_more.first.click()
                await page.wait_for_timeout(2000)
                continue
                
            if new_height == last_height:
                break
            last_height = new_height

    async def get_all_urls(self, context: BrowserContext) -> List[str]:
        page = await context.new_page()
        await Stealth().apply_stealth_async(page)
        urls: Set[str] = set()
        
        try:
            logger.info(f"Opening start URL: {config.START_URL}")
            await page.goto(config.START_URL, wait_until="networkidle", timeout=config.TIMEOUT)
            
            await self._scroll_to_bottom(page)
            
            # Extract all links that look like articles
            links = await page.locator("a[href]").element_handles()
            for link in links:
                href = await link.get_attribute("href")
                if href and "/articles/" in href and href.strip("/") != "articles":
                    full_url = urljoin(config.START_URL, href)
                    urls.add(utils.clean_url(full_url))
                    
        except Exception as e:
            logger.error(f"Error extracting URLs from main page: {e}")
        finally:
            await page.close()
            
        urls_list = list(urls)
        self.stats["total_found"] = len(urls_list)
        logger.info(f"Found {len(urls_list)} unique article URLs.")
        return urls_list

    async def process_article(self, context: BrowserContext, url: str, pbar):
        slug = utils.extract_slug(url)
        if (config.OUTPUT_FOLDER / "json" / f"{slug}.json").exists():
            self.stats["total_ignored"] += 1
            pbar.update(1)
            return
            
        async with self.semaphore:
            delay = random.uniform(5, 15)
            logger.debug(f"Waiting {delay:.2f}s before fetching {url}...")
            await asyncio.sleep(delay)
            
            for attempt in range(config.RETRY_COUNT):
                page = None
                try:
                    logger.debug(f"Processing article: {url} (Attempt {attempt+1})")
                    page = await context.new_page()
                    await Stealth().apply_stealth_async(page)
                    
                    response = await page.goto(url, wait_until="domcontentloaded", timeout=config.TIMEOUT)
                    if response and response.status >= 400:
                        logger.warning(f"Page returned status {response.status} for {url}")
                        if response.status == 403:
                            penalty = random.uniform(180, 300)
                            logger.warning(f"403 Forbidden! Cooling down for {penalty/60:.2f} minutes...")
                            await page.close()
                            await asyncio.sleep(penalty)
                            continue
                        self.stats["total_errors"] += 1
                        break
                        
                    # Wait for main content to be ready
                    try:
                        await page.wait_for_selector("article, main, .content, h1", timeout=10000)
                    except Exception:
                        logger.debug(f"Timeout waiting for selector on {url}. Proceeding anyway.")
                        pass
                        
                    html = await page.content()
                    
                    extractor = Extractor(html, url)
                    article = extractor.extract_all()
                    
                    await self.storage.save_article(article)
                    
                    if config.DOWNLOAD_IMAGES:
                        for img in article.images:
                            filename = utils.safe_filename(img.url.split("/")[-1])
                            if not filename:
                                filename = utils.safe_filename(utils.extract_slug(img.url)) + ".jpg"
                            elif not filename.lower().endswith(('.png', '.jpg', '.jpeg', '.webp', '.gif', '.svg')):
                                filename += ".jpg"
                            await self.storage.download_image(img.url, filename)
                            
                    self.stats["total_extracted"] += 1
                    logger.info(f"Successfully processed: {url}")
                    break # Success
                    
                except Exception as e:
                    logger.warning(f"Error processing {url} on attempt {attempt+1}: {e}")
                    if attempt == config.RETRY_COUNT - 1:
                        logger.error(f"Failed to process {url} after {config.RETRY_COUNT} attempts.")
                        self.stats["total_errors"] += 1
                finally:
                    if page:
                        await page.close()
            
            pbar.update(1)

    async def run(self):
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=config.HEADLESS)
            context = await browser.new_context(user_agent=config.USER_AGENT)
            
            urls = []
            urls_file = config.OUTPUT_FOLDER / "articles_urls.json"
            if urls_file.exists():
                try:
                    async with aiofiles.open(urls_file, "rb") as f:
                        content = await f.read()
                        urls = orjson.loads(content)
                    logger.info(f"Loaded {len(urls)} URLs from {urls_file}")
                    self.stats["total_found"] = len(urls)
                except Exception as e:
                    logger.warning(f"Could not load URLs from file: {e}")
                    urls = []
                    
            if not urls:
                urls = await self.get_all_urls(context)
                if not urls:
                    logger.warning("No URLs found. Exiting.")
                    await browser.close()
                    return self.stats
                    
                await self.storage.save_urls(urls)
            
            tasks = []
            with tqdm(total=len(urls), desc="Processing Articles", unit="article") as pbar:
                for url in urls:
                    task = asyncio.create_task(self.process_article(context, url, pbar))
                    tasks.append(task)
                    
                await asyncio.gather(*tasks)
                
            await browser.close()
            return self.stats

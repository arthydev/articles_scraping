import aiofiles
import orjson
import aiohttp
import asyncio
from pathlib import Path
from typing import List
from logger import logger
import config
from models import Article

class Storage:
    def __init__(self):
        self.output_dir = config.OUTPUT_FOLDER
        self.html_dir = self.output_dir / "html"
        self.md_dir = self.output_dir / "markdown"
        self.json_dir = self.output_dir / "json"
        self.img_dir = self.output_dir / "images"
        
        # Create directories
        for d in [self.output_dir, self.html_dir, self.md_dir, self.json_dir, self.img_dir]:
            d.mkdir(parents=True, exist_ok=True)
            
        # Optional: lock for global articles.json if we want to append, 
        # but we can also just write them all at the end or one by one.
        self._articles_lock = asyncio.Lock()
        self._articles_file = self.output_dir / "articles.json"
        
        # Initialize articles.json as empty list
        with open(self._articles_file, "w") as f:
            f.write("[]")

    async def save_urls(self, urls: List[str]):
        path = self.output_dir / "articles_urls.json"
        async with aiofiles.open(path, "wb") as f:
            await f.write(orjson.dumps(urls, option=orjson.OPT_INDENT_2))
        logger.info(f"Saved {len(urls)} URLs to {path}")

    async def save_article(self, article: Article):
        slug = article.slug
        if not slug:
            slug = "unknown"
            
        if config.SAVE_JSON:
            path = self.json_dir / f"{slug}.json"
            async with aiofiles.open(path, "wb") as f:
                await f.write(orjson.dumps(article.model_dump(), option=orjson.OPT_INDENT_2))
                
        if config.SAVE_HTML and article.html:
            path = self.html_dir / f"{slug}.html"
            async with aiofiles.open(path, "w", encoding="utf-8") as f:
                await f.write(article.html)
                
        if config.SAVE_MARKDOWN and article.markdown:
            path = self.md_dir / f"{slug}.md"
            async with aiofiles.open(path, "w", encoding="utf-8") as f:
                await f.write(article.markdown)
                
        # Append to global articles.json
        async with self._articles_lock:
            try:
                async with aiofiles.open(self._articles_file, "rb") as f:
                    content = await f.read()
                    data = orjson.loads(content) if content else []
            except Exception:
                data = []
                
            data.append(article.model_dump())
            
            async with aiofiles.open(self._articles_file, "wb") as f:
                await f.write(orjson.dumps(data, option=orjson.OPT_INDENT_2))

    async def download_image(self, url: str, filename: str):
        path = self.img_dir / filename
        if path.exists():
            return
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=30) as response:
                    response.raise_for_status()
                    content = await response.read()
                    async with aiofiles.open(path, "wb") as f:
                        await f.write(content)
        except Exception as e:
            logger.error(f"Failed to download image {url}: {e}")

from bs4 import BeautifulSoup
from models import Article, ImageInfo
from parser import Parser
from markdown_converter import to_markdown
import utils
from urllib.parse import urljoin
import config

class Extractor:
    def __init__(self, html: str, url: str):
        self.html = html
        self.url = url
        self.soup = BeautifulSoup(html, "lxml")
        self.parser = Parser(base_url="https://meetwillo.app")
        
    def extract_all(self) -> Article:
        # Title
        title_el = self.soup.find("h1")
        title = title_el.get_text(strip=True) if title_el else ""
        
        # SEO Meta tags
        seo = {}
        for meta in self.soup.find_all("meta"):
            name = meta.get("name") or meta.get("property")
            content = meta.get("content")
            if name and content:
                seo[name] = content
                
        # Subtitle
        subtitle = None
        subtitle_el = self.soup.find("h2")
        if subtitle_el:
            subtitle = subtitle_el.get_text(strip=True)
            
        # If title wasn't found in H1, fallback to SEO title
        if not title:
            title = seo.get("title") or seo.get("og:title", "")
            
        # Slug
        slug = utils.extract_slug(self.url)
        
        # Identify main content container
        article_container = (
            self.soup.find("article") or 
            self.soup.find("main") or 
            self.soup.find(class_=lambda x: x and "content" in x.lower()) or 
            self.soup.find("body")
        )
        
        content_html = str(article_container) if article_container else self.html
        
        # Clean HTML
        clean_html_str = self.parser.clean_html(content_html)
        clean_soup = BeautifulSoup(clean_html_str, "lxml")
        
        # Images
        images = []
        cover_image = seo.get("og:image")
        
        for img in clean_soup.find_all("img"):
            src = img.get("src")
            if not src:
                continue
            src = urljoin("https://meetwillo.app", src)
            
            img_info = ImageInfo(
                url=src,
                alt=img.get("alt"),
                title=img.get("title"),
                width=img.get("width"),
                height=img.get("height")
            )
            images.append(img_info)
            if not cover_image:
                cover_image = src
                
        # Links
        internal_links, external_links = self.parser.extract_links(clean_html_str)
        
        # Text and Markdown
        text = self.parser.extract_text(clean_html_str)
        markdown = to_markdown(clean_html_str) if config.SAVE_MARKDOWN else ""
        
        # Optional metadata heuristics
        author = None
        author_el = self.soup.find(class_=lambda x: x and "author" in x.lower())
        if author_el:
            author = author_el.get_text(strip=True)
            
        published_at = None
        date_el = self.soup.find("time") or self.soup.find(class_=lambda x: x and "date" in x.lower())
        if date_el:
            published_at = date_el.get("datetime") or date_el.get_text(strip=True)
            
        reading_time = None
        rt_el = self.soup.find(string=lambda text: text and "min read" in text.lower())
        if rt_el:
            reading_time = rt_el.strip()
            
        category = None
        category_el = self.soup.find(class_=lambda x: x and "category" in x.lower())
        if category_el:
            category = category_el.get_text(strip=True)
            
        tags = []
        tags_container = self.soup.find(class_=lambda x: x and "tags" in x.lower())
        if tags_container:
            tags = [t.get_text(strip=True) for t in tags_container.find_all("a")]

        return Article(
            url=self.url,
            slug=slug,
            title=title,
            subtitle=subtitle,
            author=author,
            published_at=published_at,
            reading_time=reading_time,
            category=category,
            tags=tags,
            cover_image=cover_image,
            images=images,
            internal_links=internal_links,
            external_links=external_links,
            seo=seo,
            html=clean_html_str,
            markdown=markdown,
            text=text
        )

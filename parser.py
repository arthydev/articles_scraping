from bs4 import BeautifulSoup
from typing import List, Tuple
from urllib.parse import urljoin, urlparse

class Parser:
    def __init__(self, base_url: str):
        self.base_url = base_url

    def clean_html(self, html: str) -> str:
        """Removes unwanted elements from HTML to isolate main content."""
        soup = BeautifulSoup(html, "lxml")
        
        # Tags and classes to remove based on requirements
        selectors_to_remove = [
            "header", "footer", "nav", "aside", "script", "style", 
            "svg", "button", "iframe", "form",
            "[class*='nav']", "[class*='header']", "[class*='footer']",
            "[class*='newsletter']", "[class*='sidebar']", "[class*='share']",
            "[class*='comment']", "[class*='cta']", "[id*='comment']",
            "[class*='popup']", "[class*='modal']"
        ]
        
        for selector in selectors_to_remove:
            for el in soup.select(selector):
                el.decompose()
                
        # Also remove hidden elements
        for el in soup.find_all(style=lambda value: value and "display: none" in value.lower()):
            el.decompose()
            
        return str(soup)

    def extract_text(self, html: str) -> str:
        """Extracts plain text from HTML."""
        soup = BeautifulSoup(html, "lxml")
        return soup.get_text(separator="\n", strip=True)

    def extract_links(self, html: str) -> Tuple[List[str], List[str]]:
        """Extracts and separates internal and external links."""
        soup = BeautifulSoup(html, "lxml")
        internal = set()
        external = set()
        
        base_domain = urlparse(self.base_url).netloc
        
        for a in soup.find_all("a", href=True):
            href = a["href"]
            full_url = urljoin(self.base_url, href)
            parsed = urlparse(full_url)
            
            if parsed.scheme in ["http", "https"]:
                if parsed.netloc == base_domain:
                    internal.add(full_url)
                else:
                    external.add(full_url)
                    
        return list(internal), list(external)

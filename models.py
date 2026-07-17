from pydantic import BaseModel, HttpUrl, Field
from typing import List, Optional, Dict, Any

class ImageInfo(BaseModel):
    url: str
    alt: Optional[str] = None
    title: Optional[str] = None
    width: Optional[str] = None
    height: Optional[str] = None

class Article(BaseModel):
    url: str
    slug: str
    title: str
    subtitle: Optional[str] = None
    author: Optional[str] = None
    published_at: Optional[str] = None
    reading_time: Optional[str] = None
    category: Optional[str] = None
    tags: List[str] = Field(default_factory=list)
    cover_image: Optional[str] = None
    images: List[ImageInfo] = Field(default_factory=list)
    internal_links: List[str] = Field(default_factory=list)
    external_links: List[str] = Field(default_factory=list)
    seo: Dict[str, Any] = Field(default_factory=dict)
    html: str
    markdown: str
    text: str

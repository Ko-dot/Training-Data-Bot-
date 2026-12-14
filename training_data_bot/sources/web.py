from pathlib import Path
from typing import Union
from urllib.parse import urlparse
import httpx

from ..core.exceptions import DocumentLoadError
from ..models import Document, DocumentType
from .base import BaseLoader


class WebLoader(BaseLoader):
    """The Website Specialist Loader."""

    def __init__(self):
        super().__init__()
        self.supported_formats = [DocumentType.URL]

    async def load_single(self, source: Union[str, Path], **kwargs) -> Document:
        url = str(source)
        if not url.startswith(("http://", "https://")):
            raise DocumentLoadError(f"Invalid URL: {url}", file_path=url)

        raw_html, content = await self._fetch_url_content(url)
        title = self._extract_title(url, raw_html)

        return self.create_document(
            title=title,
            content=content,
            source=url,
            doc_type=DocumentType.URL,
            extraction_method="WebLoader.httpx",
        )

    async def _fetch_url_content(self, url: str) -> tuple[str, str]:
        async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
            response = await client.get(url)
            response.raise_for_status()
            content_type = response.headers.get("content-type", "").lower()
            if "text/html" in content_type:
                return response.text, self._extract_html_text(response.text)
            return response.text, response.text

    def _extract_html_text(self, html: str) -> str:
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html, "html.parser")
            for script in soup(["script", "style"]):
                script.decompose()
            text = soup.get_text()
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            return "\n".join(chunk for chunk in chunks if chunk)
        except ImportError:
            return html

    def _extract_title(self, url: str, content: str) -> str:
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(content, "html.parser")
            title_tag = soup.find("title")
            if title_tag and title_tag.text.strip():
                return title_tag.text.strip()
        except ImportError:
            pass
        parsed = urlparse(url)
        return (parsed.netloc + parsed.path) or url
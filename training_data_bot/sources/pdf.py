import asyncio
from pathlib import Path
from typing import Union

from ..core.exceptions import DocumentLoadError
from ..models import Document, DocumentType
from .base import BaseLoader


class PDFLoader(BaseLoader):
    """The Heavy-Duty PDF Loader using PyMuPDF."""

    def __init__(self):
        super().__init__()
        self.supported_formats = [DocumentType.PDF]

    async def load_single(self, source: Union[str, Path], **kwargs) -> Document:
        path = Path(source)
        if not path.exists():
            raise DocumentLoadError(f"File not found: {path}", file_path=str(path))

        content = await self._extract_pdf_text(path)
        return self.create_document(
            title=path.stem,
            content=content,
            source=path,
            doc_type=DocumentType.PDF,
            extraction_method="PDFLoader.pymupdf",
        )

    async def _extract_pdf_text(self, path: Path) -> str:
        def _extract_text():
            try:
                import fitz  # PyMuPDF
                doc = fitz.open(path)
                text_parts = []
                for page_num in range(doc.page_count):
                    page = doc[page_num]
                    text = page.get_text()
                    if text.strip():
                        text_parts.append(f"Page {page_num + 1}:\n{text}")
                doc.close()
                return "\n\n".join(text_parts)
            except ImportError:
                raise DocumentLoadError(
                    "PyMuPDF package required for PDF files. Install with: pip install PyMuPDF"
                )

        return await asyncio.to_thread(_extract_text)
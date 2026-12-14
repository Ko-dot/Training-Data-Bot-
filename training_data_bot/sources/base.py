from abc import ABC, abstractmethod
import asyncio
from datetime import datetime
from pathlib import Path
from typing import List, Union
from uuid import uuid4

from ..core.logging import get_logger
from ..core.exceptions import DocumentLoadError
from ..models import Document, DocumentType


class BaseLoader(ABC):
    """Master blueprint for all document loaders."""

    def __init__(self):
        self.logger = get_logger(f"loader.{self.__class__.__name__}")
        self.supported_formats: List[DocumentType] = []

    @abstractmethod
    async def load_single(self, source: Union[str, Path], **kwargs) -> Document:
        """Every loader MUST know how to load one document."""
        pass

    async def load_multiple(
        self, sources: List[Union[str, Path]], max_workers: int = 4
    ) -> List[Document]:
        """Parallel loading with semaphore traffic control."""
        semaphore = asyncio.Semaphore(max_workers)

        async def load_with_semaphore(src):
            async with semaphore:
                return await self.load_single(src)

        tasks = [load_with_semaphore(source) for source in sources]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        documents = []
        for res in results:
            if isinstance(res, Document):
                documents.append(res)
            else:
                self.logger.error(f"Failed to load item: {res}")
        return documents

    def get_document_type(self, source: Union[str, Path]) -> DocumentType:
        """Automatic format detection."""
        source_str = str(source)
        if source_str.startswith(("http://", "https://")):
            return DocumentType.URL
        suffix = Path(source_str).suffix.lower().strip(".")
        try:
            return DocumentType(suffix)
        except ValueError:
            raise DocumentLoadError(f"Unsupported file format: .{suffix}", file_path=source_str)

    def create_document(
        self,
        title: str,
        content: str,
        source: Union[str, Path],
        doc_type: DocumentType,
        **kwargs,
    ) -> Document:
        """Document creation factory."""
        return Document(
            id=uuid4(),
            title=title,
            content=content,
            source=str(source),
            doc_type=doc_type,
            word_count=len(content.split()),
            char_count=len(content),
            created_at=datetime.utcnow(),
            **kwargs,
        )
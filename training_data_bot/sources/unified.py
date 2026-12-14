import asyncio
from pathlib import Path
from typing import List, Union

from ..core.exceptions import DocumentLoadError
from ..core.logging import LogContext
from ..models import Document, DocumentType
from .base import BaseLoader
from .document import DocumentLoader
from .pdf import PDFLoader
from .web import WebLoader


class UnifiedLoader(BaseLoader):
    """The Smart Traffic Controller that routes sources to specialist loaders."""

    def __init__(self):
        super().__init__()
        self.document_loader = DocumentLoader()
        self.pdf_loader = PDFLoader()
        self.web_loader = WebLoader()
        self.supported_formats = list(DocumentType)

    def _get_loader(self, source: Union[str, Path]) -> BaseLoader:
        source_str = str(source)
        if source_str.startswith(("http://", "https://")):
            return self.web_loader

        path = Path(source_str)
        if not path.exists():
            raise DocumentLoadError(f"File does not exist: {path}", file_path=source_str)

        doc_type = self.get_document_type(path)
        if doc_type == DocumentType.PDF:
            return self.pdf_loader
        elif doc_type in self.document_loader.supported_formats:
            return self.document_loader
        raise DocumentLoadError(f"No loader available for {doc_type}", file_path=source_str)

    async def load_single(self, source: Union[str, Path], **kwargs) -> Document:
        with LogContext("unified_load_single", source=str(source)):
            try:
                loader = self._get_loader(source)
                document = await loader.load_single(source, **kwargs)
                self.logger.debug(f"Successfully loaded {source}")
                return document
            except Exception as e:
                raise DocumentLoadError(
                    f"Failed to load document from {source}: {e}",
                    file_path=str(source),
                    cause=e,
                )

    def _find_supported_files(
        self, directory: Path, recursive: bool = True
    ) -> List[Path]:
        patterns = ["*.pdf", "*.txt", "*.md", "*.html", "*.docx", "*.json", "*.csv"]
        files: List[Path] = []
        for pattern in patterns:
            if recursive:
                files.extend(directory.rglob(pattern))
            else:
                files.extend(directory.glob(pattern))
        return sorted(files)

    async def load_directory(
        self, directory: Union[str, Path], recursive: bool = True, max_workers: int = 4
    ) -> List[Document]:
        dir_path = Path(directory)
        if not dir_path.is_dir():
            raise DocumentLoadError(f"Not a valid directory: {dir_path}")

        sources = self._find_supported_files(dir_path, recursive=recursive)
        semaphore = asyncio.Semaphore(max_workers)

        async def load_with_semaphore(src):
            async with semaphore:
                return await self.load_single(src)

        tasks = [load_with_semaphore(source) for source in sources]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        documents: List[Document] = []
        for result in results:
            if isinstance(result, Document):
                documents.append(result)
            else:
                self.logger.error(f"Failed to load: {result}")
        return documents
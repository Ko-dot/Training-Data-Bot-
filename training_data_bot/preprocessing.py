from typing import List
from .models import Document, TextChunk


class TextPreprocessor:
    """Cuts raw documents into bite-sized TextChunks."""

    def chunk_document(self, document: Document, chunk_size: int = 500) -> List[TextChunk]:
        text = document.content.strip()
        if not text:
            return []

        chunks: List[TextChunk] = []
        for idx, start in enumerate(range(0, len(text), chunk_size)):
            end = min(start + chunk_size, len(text))
            piece = text[start:end]
            chunks.append(
                TextChunk(
                    document_id=document.id,
                    content=piece,
                    start_index=start,
                    end_index=end,
                    chunk_index=idx + 1,
                    token_count=len(piece.split()),
                )
            )
        return chunks
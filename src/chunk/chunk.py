from abc import ABC, abstractmethod
from src.model import Chunk, Document
from pydantic import BaseModel, Field


class ChunkStrategy(ABC, BaseModel):
    max_chunk_size: int = Field(gt=0, le=2000)
    overlap: int = Field(ge=0, le=500, default=0)
    
    @abstractmethod
    def chunk(doc: Document) -> Chunk:
        """Split one document into chunks.

        Args:
            doc: The document to split.

        Returns:
            Its chunks, in file order.
        """
        raise NotImplementedError("Subclasses must implement chunk(doc)")

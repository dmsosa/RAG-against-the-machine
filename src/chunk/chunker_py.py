
from src.model.models import Chunk, Document
from typing import Any

from src.chunk.chunk import ChunkStrategy, Language
from src.chunk.chunker_character import ChunkStrategyCharRecursive


class ChunkStrategyPython(ChunkStrategyCharRecursive):
    """Attempts to split the text along Python syntax."""
    def model_post_init(self, __context: Any) -> None:
        # runs after validation, on every construction path
        # (including model_validate, from_json, etc.)
        self.separators = self.get_separators_for_language(Language.PYTHON)
        self._is_separator_regex = True
        return super().model_post_init(__context)

class ChunkStrategyPy(ChunkStrategy):

    def chunk_text(self, doc: Document) -> list[str]:
        """
        Split a python document into chunks.

        Uses semantic boundaries to avoid creating chunks
        with poor context.
        """
        text = text
        start = 0
        size = self.max_chunk_size
        results = []

        while start < len(text):
            end = min(start + size, len(text))

            chunk = text[start: end]
            if chunk.strip():
                results.append(Chunk(
                    file_path=doc.file_path,
                    first_character_index=start,
                    last_character_index=end,
                    text=chunk
                ))

            start = end - self.chunk_overlap

        return results

    



from typing import Any, Callable, Literal
from pydantic import Field
import regex as re

from src.chunk.chunk import ChunkStrategy, Language
from src.model.models import Chunk, Document


class ChunkStrategyChar(ChunkStrategy):
    separator: tuple[str, ...] = Field(
        default="\n\n"
        )
    is_sep_regexp: bool = False

    def chunk_text(self, doc: Document) -> list[str]:
        """
        Split a python document into chunks.

        Uses recursion to split text with a hierarchy
        of separators. This characterSplitter just
        uses the paragraph separator...
        
        Receives:
        text
        separators
        chunk_size
        overlap
        len_function

        Returns:
        a list of chunks (a text with also metadata indicating
        properties like start_index and end_index)

        the base case of this recursive function is the one
        where the text itself is less than chunk_size,
        or also when there are no more separators left.
        In the latter case, it will just do a hard_cut as
        the TextSplitter Strategy would do. Note this will
        only happen if we receive a ridiculously long word
        that exceed chunk size, like:
        Supercalifragilisticexpialidocious
        
        After splitting, we iterate through each part
        It creates a buffer, which is the one that will be
        added to the return array, if adding a 
        given part to the buffer is still less than chunk_size,
        it gots accepted as official part of the buffer.

        Otherwise, the buffer is added to the array and
        if the length of the part itself fits chunk_size,
        it is assigned to be the next buffer.

        In case appending the buffer + part, and also the
        part itself exceed the buffer size, 
        with poor context.
        """
        return self._split_recursive(text, self.separators)


    def _hard_cut(self, text: str) -> list[str]:
        step = max(1, self.max_chunk_size - self.chunk_overlap)
        return [
            text[i : i + self.max_chunk_size]
            for i in range(0, len(text), step)
        ]

    def _split_recursive(self, text: str, seps: tuple[str]) -> list[str]:

        if self.len_fn(text) <= self.max_chunk_size:
            return [text] if text else []

        sep = seps[0]
        next_seps = seps[1:]

        if sep == "":
            return self._hard_cut(text)

        parts = text.split(sep)
        final_chunks: list[str] = []
        buffer = ""

        for part in parts:
            candidate = f"{buffer}{sep}{part}" if buffer else part

            if self.len_fn(part) <= self.max_chunk_size:
                buffer = candidate
            else:
                if buffer:
                    final_chunks.append(buffer)
                    buffer = ""
                else:
                    # Recursively break oversized parts
                    sub_chunks = self._split_recursive(part, next_seps)
                    if sub_chunks:
                        # Keep the last chunk of this
                        # function in case it can be merged later
                        final_chunks.extend(sub_chunks[:-1])
                        buffer = sub_chunks[-1]

        if buffer:
            final_chunks.append(buffer)

        return final_chunks


def _split_text_with_regex(
        text: str, separator: str, *,
        keep_separator: bool | Literal["start", "end"]
) -> list[str]:

    if separator:
        if keep_separator:
            parts = re.split(f"({separator})", text)
            if keep_separator == "end":
                pass
        else:
            parts = re.split(separator, text)
    else:
        parts = list(text)
    return [s for s in parts if s]
class ChunkStrategyCharRecursive(ChunkStrategy):
    separators: tuple[str, ...] = Field(
        default=["\n\n", "\n", ". ", " ", ""]
        )

    def chunk_text(self, doc: Document) -> list[str]:
        """
        Split a python document into chunks.

        Uses recursion to split text with a hierarchy
        of separators. Starting from bigger logical
        boundaries (like paragraphs), it does not always
        create chunks with the exact chunk_size, usually
        creates smaller chunks, in order to avoid connecting
        parts that would exceed the chunk size.
        
        Receives:
        text
        separators
        chunk_size
        overlap
        len_function

        Returns:
        a list of chunks (a text with also metadata indicating
        properties like start_index and end_index)

        the base case of this recursive function is the one
        where the text itself is less than chunk_size,
        or also when there are no more separators left.
        In the latter case, it will just do a hard_cut as
        the TextSplitter Strategy would do. Note this will
        only happen if we receive a ridiculously long word
        that exceed chunk size, like:
        Supercalifragilisticexpialidocious
        
        After splitting, we iterate through each part
        It creates a buffer, which is the one that will be
        added to the return array, if adding a 
        given part to the buffer is still less than chunk_size,
        it gots accepted as official part of the buffer.

        Otherwise, the buffer is added to the array and
        if the length of the part itself fits chunk_size,
        it is assigned to be the next buffer.

        In case appending the buffer + part, and also the
        part itself exceed the buffer size, 
        with poor context.
        """
        text = doc.text
        raw_chunks = self._split_recursive(text, self.separators)
        if self.chunk_overlap <= 0 or len(raw_chunks) <= 1:
            return raw_chunks

        overlapped: list[str] = []
        for idx, chunk in enumerate(raw_chunks):
            if idx == 0:
                overlapped.append(chunk)
            else:
                prev = raw_chunks[idx - 1]
                prefix = prev[-self.chunk_overlap:]
                combined = f"{prefix}{chunk}"
                overlapped.append(combined)
        return overlapped


    def _hard_cut(self, text: str) -> list[str]:
        step = max(1, self.max_chunk_size - self.chunk_overlap)
        return [
            text[i : i + self.max_chunk_size]
            for i in range(0, len(text), step)
        ]

    def _split_recursive(self, text: str, seps: tuple[str]) -> list[str]:

        if self.len_fn(text) <= self.max_chunk_size:
            return [text] if text else []

        sep = seps[0]
        next_seps = seps[1:]

        if sep == "":
            return self._hard_cut(text)

        parts = text.split(sep)
        final_chunks: list[str] = []
        buffer = ""

        for part in parts:
            candidate = f"{buffer}{sep}{part}" if buffer else part

            if self.len_fn(candidate) <= self.max_chunk_size:
                buffer = candidate
            else:
                if buffer:
                    final_chunks.append(buffer)
                    buffer = ""
                else:
                    # Recursively break oversized parts
                    sub_chunks = self._split_recursive(part, next_seps)
                    if sub_chunks:
                        # Keep the last chunk of this
                        # function in case it can be merged later
                        final_chunks.extend(sub_chunks[:-1])
                        buffer = sub_chunks[-1]

        if buffer:
            final_chunks.append(buffer)

        return final_chunks

    @classmethod
    def from_language(
        cls, language: Language, **kwargs: Any
    ) -> "ChunkStrategyCharRecursive":
        """Return an instance of this class based on a specific language.

        This method initializes the text splitter with language-specific separators.

        Args:
            language: The language to configure the text splitter for.
            **kwargs: Additional keyword arguments to customize the splitter.

        Returns:
            An instance of the text splitter configured for the specified language.
        """
        separators = cls.get_separators_for_language(language)
        return cls(separators=separators, is_separator_regex=True, **kwargs)
    
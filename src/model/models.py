from typing import List
import uuid

from pydantic import BaseModel, Field


class Document(BaseModel):
    """A whole corpus file read into memory.

    Attributes:
        file_path: Path relative to the project root.
        text: Full content of the file.
    """

    file_path: str
    text: str


class MinimalSource(BaseModel):
    file_path: str
    first_character_index: int
    last_character_index: int


class Chunk(MinimalSource):
    content: str

    def key(self) -> tuple[str, int]:
        """The key the index sorts its chunks by: file, then position.

        A chunk id is the chunk's position in the index, so the full and
        the incremental index must sort the same way to give the same ids.
        Both use this method, so the order is defined in one place.

        Returns:
            ``(file_path, first_character_index)``.
        """
        return (self.file_path, self.first_character_index)


class UnansweredQuestion(BaseModel):
    question_id: str = Field(
        default_factory=lambda: str(uuid.uuid4())
        )
    question: str


class AnsweredQuestion(UnansweredQuestion):
    sources: List[MinimalSource]
    answer: str


class RagDataset(BaseModel):
    rag_questions: List[AnsweredQuestion | UnansweredQuestion]


class MinimalSearchResults(BaseModel):
    question_id: str
    question: str
    retrieved_sources: List[MinimalSource]


class MinimalAnswer(MinimalSearchResults):
    answer: str


class StudentSearchResults(BaseModel):
    search_results: List[MinimalSearchResults]
    k: int


class StudentSearchResultsAndAnswer(BaseModel):
    search_results: List[MinimalAnswer]
    k: int


class Corpus(BaseModel):
    """What ``CorpusReader.read`` found in the corpus folder.

    Attributes:
        documents: The files read successfully.
        skipped: Paths of the files that could not be read.
    """

    documents: list[Document] = Field(default_factory=list)
    skipped: list[str] = Field(default_factory=list)

    @property
    def found(self) -> int:
        """Number of candidate files, read or skipped."""
        return len(self.documents) + len(self.skipped)

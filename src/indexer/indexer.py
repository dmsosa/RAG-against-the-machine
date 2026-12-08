from pathlib import Path
from typing import Any

from src.chunk.chunker_character import ChunkStrategyChar, ChunkStrategyCharRecursive
from src.chunk.chunker_md import ChunkStrategyMd
from src.chunk.chunker_py import ChunkStrategyPython
from src.model import Chunk, \
    Corpus, \
    Document
from pydantic import BaseModel, DirectoryPath, Field
from src.indexer.reader import CorpusReader
from tqdm import tqdm
from src.utils import print_chunks
from src.utils.utils import print_chunks_str

class Indexer(BaseModel):
    max_chunk_size: int = Field(gt=0, le=2000, default=2000)
    raw_dir: Path = DirectoryPath(default=Path("/data/raw/"))
    index_dir: Path = DirectoryPath(default=Path("/data/processed/"))
    corpus: Corpus = Field(default_factory=Corpus)

    def model_post_init(self, _ctx: Any) -> None:
        reader = CorpusReader(path=self.raw_dir)
        self.corpus = reader.read_protected()

    def _chunk_corpus(self, docs: list[Document]) -> list[Chunk]:
        results: list[Chunk] = []
        chunkerpy = ChunkStrategyPython(
            max_chunk_size=self.max_chunk_size
            )
        chunkermd = ChunkStrategyMd(
            max_chunk_size=self.max_chunk_size
            )
        chunkerrecursive = ChunkStrategyCharRecursive(
            max_chunk_size=self.max_chunk_size
            )
        chunkertext = ChunkStrategyChar(
            max_chunk_size=self.max_chunk_size
            )
        i = 0
        for doc in tqdm(
            docs,
            desc="Chunking files in progress",
            unit="file",
            disable =not docs
            ):
            if i > 5:
                break
            res = None
            try:
                if doc.file_path.endswith(".py"):
                    res = chunkertext.chunk_text(doc)
                elif doc.file_path.endswith((".md", ".txt")):
                    res = chunkertext.chunk_text(doc)
                else:
                    res = chunkerrecursive.chunk_text(doc)
                i += 1
            except Exception as e:
                print(
                f"Could not chunk this document: {doc.file_path}:\n"
                f"  --- {e}"
                )
            if res is None:
                continue
            results.extend(res)


        return results

    def build_index(self) -> None:
        chunks = self._chunk_corpus(self.corpus.documents)
        print(
            f"Index done, succesfully chunked {len(chunks)} files."
            )
        print_chunks_str(chunks, full=True)
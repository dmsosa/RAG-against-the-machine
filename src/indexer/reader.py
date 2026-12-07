import os
from pathlib import Path
from typing import Any, ClassVar

from pydantic import BaseModel
from src.exception import CorpusError
from src.model import Corpus, Document
from tqdm import tqdm




class CorpusReader(BaseModel):
    path: Path
    allowed_files: ClassVar[frozenset[str]] = frozenset({'.py', '.md', '.txt'})
    root: ClassVar[Path] = Path(__file__).resolve().parent.parent.parent

    def model_post_init(self, _ctx: Any) -> None:
        """
        The os.path.abspath() function in Python returns
        a normalized absolutized version of a given pathname.
        It converts relative paths into absolute paths 
        by combining the input path with the current working 
        directory (os.getcwd()), and it normalizes the result 
        by removing redundant separators and up-level 
        references like . and ..

        script_path = os.path.abspath(__file__)
        print(script_path)
        # Output: '/full/path/to/this_script.py'
        """
        self.path = Path(os.path.abspath(self.path))

    def _checked_files(self) -> list[Path]:
        """Check the corpus folder and list its valid files.

        Shared by every method that walks the corpus, so they all accept
        and refuse the same folders.

        Returns:
            The files with a valid extension, sorted (``_list_files``).

        Raises:
            CorpusError: The folder does not exist, is outside the
                project root, or has no file with a valid extension.
        """

        if not self.path.is_relative_to(self.root):
            raise CorpusError(
                f"Corpus folder {self.path} is outside the "
                f"project root {self.root}"
            )
        files = sorted(
            path for path in self.path.rglob("*")
            if path.suffix in self.allowed_files and path.is_file()
        )
        if not files:
            raise CorpusError(
                "No valid files to read "
                f"in {self.path}"
            )
        return files

    def _create_document(self, file: Path) -> Document | None:
        """
        Read one file as UTF-8,
        or return None if it cannot be read.
        """
        try:
            text = file.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            return None
        return Document(
            file_path=self._relative_path(file),
            text=text
            )

    def _relative_path(self, file: Path) -> str:
        """Path of ``file`` relative to the project root, with ``/``.

        Raises:
            CorpusError: The file is outside the project root.
        """
        try:
            return file.relative_to(self.root).as_posix()
        except ValueError as e:
            raise CorpusError(
                f"{file} is outside the project root "
                f"{self.root}"
            ) from e
        
   
    def read_protected(self) -> Corpus:
        checked_files = self._checked_files()
        files_read: list[Document] = []
        skipped: list[Document] = []
        for file in tqdm(
            checked_files,
            desc="Corpus reading in progres...",
            unit="file",
            disable=not checked_files
        ):
            document = self._create_document(file)
            if document is not None:
                files_read.append(document)
            else:
                skipped.append(self._relative_path(file))
        if not files_read:
            raise CorpusError(
                f"No readable files in {self.path}: "
                f"{len(checked_files)} found, none could be read as UTF-8 text"
            )

        return Corpus(documents=files_read, skipped=skipped)

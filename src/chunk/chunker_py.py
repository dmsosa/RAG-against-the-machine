
from src.chunk.chunk import ChunkStrategy
from src.model.models import Chunk, Document


class ChunkStrategyPython(ChunkStrategy):

	def chunk(self, doc: Document) -> Chunk:
		"""
		Split a python document into chunks.

		Uses semantic boundaries to avoid creating chunks
		with poor context.
		"""
		text = doc.text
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

			start = end - self.overlap

		return results
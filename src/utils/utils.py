from src.model.models import Chunk


def print_chunks(chunks: list[Chunk], *, full: bool = False) -> None:
    for chunk in chunks:
        print("=" * 100)
        print(f"  file:  {chunk.file_path}")
        print(f"  span:  [{chunk.first_character_index} … {chunk.last_character_index}]")
        print("-" * 100)
        if full or len(chunk.content) <= 200:
            print(chunk.content)
        else:
            print(chunk.content[:200] + "…")
        print()


def print_chunks_str(chunks: list[str], *, full: bool = False) -> None:
    for chunk in chunks:
        print("=" * 100)
        if full or len(chunk) <= 200:
            print(chunk)
        else:
            print(chunk[:200] + "…")
        print()

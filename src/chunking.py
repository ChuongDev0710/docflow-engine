
import math
import tiktoken

from pathlib import Path

CHUNK_SIZE = 800
CHUNK_OVERLAP = 400

encoding = tiktoken.get_encoding("cl100k_base")


def estimate_chunks(file_path: Path) -> int:
    content = file_path.read_text(encoding="utf-8")

    token_count = len(
        encoding.encode(content, disallowed_special=())
    )

    if token_count == 0:
        return 0

    if token_count <= CHUNK_SIZE:
        return 1

    stride = CHUNK_SIZE - CHUNK_OVERLAP

    return 1 + math.ceil(
        (token_count - CHUNK_SIZE) / stride
    )

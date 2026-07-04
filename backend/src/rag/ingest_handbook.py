import re
from pathlib import Path

import numpy as np
from sentence_transformers import SentenceTransformer

HANDBOOK_PATH = Path(__file__).resolve().parents[2] / "data" / "kb" / "employee_handbook.md"
INDEX_PATH = Path(__file__).resolve().parents[2] / "data" / "handbook_index.npz"

EMBEDDING_MODEL_NAME = "all-MiniLM-L6-v2"

_HEADING_RE = re.compile(r"^(#{1,3})\s+(.*)$")


def chunk_markdown(markdown_text: str) -> list[dict]:
    """Split into one chunk per ## or ### heading. A ## section's own
    intro text (before its first ### subsection, or when it has no
    subsections at all) becomes its own chunk under that ## title."""
    lines = markdown_text.splitlines()

    sections: list[dict] = []
    current = None

    for line in lines:
        match = _HEADING_RE.match(line)
        if match:
            level = len(match.group(1))
            title = match.group(2).strip()

            if level == 1:
                continue

            if current is not None:
                sections.append(current)
            current = {"title": title, "body": []}
        else:
            if current is not None:
                current["body"].append(line)

    if current is not None:
        sections.append(current)

    chunks = []
    for section in sections:
        body_text = "\n".join(section["body"]).strip()
        if not body_text:
            continue
        chunks.append({"title": section["title"], "text": f"{section['title']}\n\n{body_text}"})

    return chunks


def build_index() -> None:
    markdown_text = HANDBOOK_PATH.read_text(encoding="utf-8")
    chunks = chunk_markdown(markdown_text)

    model = SentenceTransformer(EMBEDDING_MODEL_NAME)
    texts = [chunk["text"] for chunk in chunks]
    embeddings = model.encode(texts, normalize_embeddings=True)

    titles = np.array([chunk["title"] for chunk in chunks], dtype=object)

    INDEX_PATH.parent.mkdir(parents=True, exist_ok=True)
    np.savez(
        INDEX_PATH,
        embeddings=np.asarray(embeddings, dtype=np.float32),
        titles=titles,
        texts=np.array(texts, dtype=object),
    )

    print(f"Indexed {len(chunks)} chunks from {HANDBOOK_PATH.name} -> {INDEX_PATH}")


if __name__ == "__main__":
    build_index()

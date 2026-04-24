#!/usr/bin/env python3
"""Index all .md files into ChromaDB for semantic search."""

import argparse
import hashlib
import os

import chromadb
from sentence_transformers import SentenceTransformer

from .config import (
    CHROMA_DIR,
    COLLECTION_NAME,
    DEFAULT_SKIP_DIR_NAMES,
    MODEL_NAME,
    ROOT_DIR,
)

SKIP_DIR_NAMES = DEFAULT_SKIP_DIR_NAMES


def find_md_files(root_dir: str) -> list[str]:
    md_files: list[str] = []
    for dirpath, dirnames, filenames in os.walk(root_dir):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIR_NAMES]
        for f in filenames:
            if f.endswith(".md"):
                md_files.append(os.path.join(dirpath, f))
    return md_files


def split_into_chunks(
    text: str,
    filepath: str,
    chunk_size: int = 500,
    overlap_words: int = 50,
) -> list[dict]:
    chunks: list[dict] = []
    paragraphs = text.split("\n\n")
    current_chunk = ""
    current_start = 0
    char_pos = 0

    for para in paragraphs:
        if len(current_chunk) + len(para) > chunk_size and current_chunk:
            chunks.append(
                {
                    "text": current_chunk.strip(),
                    "source": filepath,
                    "chunk_id": f"{filepath}:{current_start}",
                }
            )
            words = current_chunk.split()
            overlap_text = " ".join(words[-overlap_words:]) if len(words) > overlap_words else ""
            current_chunk = overlap_text + "\n\n" + para
            current_start = char_pos
        else:
            current_chunk += "\n\n" + para if current_chunk else para
        char_pos += len(para) + 2

    if current_chunk.strip():
        chunks.append(
            {
                "text": current_chunk.strip(),
                "source": filepath,
                "chunk_id": f"{filepath}:{current_start}",
            }
        )
    return chunks


def index(root_dir: str | None = None) -> None:
    target = os.path.abspath(root_dir) if root_dir else ROOT_DIR
    print(f"Indexing folder: {target}")
    print(f"Loading model {MODEL_NAME}...")
    model = SentenceTransformer(MODEL_NAME)

    client = chromadb.PersistentClient(path=CHROMA_DIR)
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )

    md_files = find_md_files(target)
    print(f"Found {len(md_files)} .md files")

    all_chunks: list[dict] = []
    for filepath in md_files:
        rel_path = os.path.relpath(filepath, target)
        try:
            with open(filepath, "r", encoding="utf-8") as f:
                text = f.read()
        except OSError:
            continue
        if not text.strip():
            continue
        all_chunks.extend(split_into_chunks(text, rel_path))

    print(f"Total chunks: {len(all_chunks)}")

    batch_size = 64
    for i in range(0, len(all_chunks), batch_size):
        batch = all_chunks[i : i + batch_size]
        texts = [c["text"] for c in batch]
        embeddings = model.encode(texts).tolist()
        ids = [hashlib.md5(c["chunk_id"].encode(), usedforsecurity=False).hexdigest() for c in batch]
        metadatas = [{"source": c["source"]} for c in batch]
        collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
        )

    print(f"Done! {len(all_chunks)} chunks indexed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Index .md files into ChromaDB for semantic search."
    )
    parser.add_argument(
        "folder",
        nargs="?",
        default=None,
        help="Root folder to walk for .md files (default: project root).",
    )
    args = parser.parse_args()
    index(root_dir=args.folder)

#!/usr/bin/env python3
"""MCP server for semantic search."""

import os
import subprocess
import sys

import chromadb
from mcp.server.fastmcp import FastMCP
from sentence_transformers import SentenceTransformer

from .config import CHROMA_DIR, COLLECTION_NAME, MODEL_NAME

mcp = FastMCP("project-search")

_model: SentenceTransformer | None = None
_collection = None


def _index_cmd_hint() -> str:
    return f"{sys.executable} -m mcp_semantic_search.index"


def _no_index_text() -> str:
    return (
        "No search index found. From the project root, run: "
        f"{_index_cmd_hint()} (or use the reindex tool after you have created an index at least once). "
        "With an editable install: pip install -e ., then: python -m mcp_semantic_search.index from the repo."
    )


def get_model() -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def get_collection():
    """Return the Chroma collection, or None if the index was never created."""
    global _collection
    if _collection is not None:
        return _collection
    if not os.path.isdir(CHROMA_DIR):
        return None
    try:
        client = chromadb.PersistentClient(path=CHROMA_DIR)
        _collection = client.get_collection(COLLECTION_NAME)
    except Exception:
        _collection = None
    return _collection


def _cosine_score_percent(distance: float) -> float:
    """Map Chroma cosine distance in [0, 2] to a 0-100% style score (higher = closer match)."""
    clamped = max(0.0, min(2.0, float(distance)))
    return round((1.0 - clamped / 2.0) * 100, 1)


@mcp.tool()
def semantic_search(query: str, n_results: int = 5) -> str:
    """Search project knowledge base by meaning, not just keywords.

    Args:
        query: Natural language question or topic to search for
        n_results: Number of results to return (default 5)
    """
    collection = get_collection()
    if collection is None:
        return _no_index_text()

    model = get_model()
    embedding = model.encode([query]).tolist()
    results = collection.query(
        query_embeddings=embedding,
        n_results=n_results,
        include=["documents", "metadatas", "distances"],
    )

    ids0 = results.get("ids") and results["ids"][0]
    if not ids0:
        return "No results found."

    output = []
    for i in range(len(ids0)):
        source = results["metadatas"][0][i]["source"]
        distance = results["distances"][0][i]
        score = _cosine_score_percent(distance)
        text = results["documents"][0][i]
        output.append(
            f"### [{source}] (cosine distance: {float(distance):.4f}, match score ~{score}%)\n{text}"
        )

    return "\n\n---\n\n".join(output)


@mcp.tool()
def reindex(folder: str = "") -> str:
    """Reindex all .md files. Run after significant changes.

    Args:
        folder: Optional path to the root folder to index.
                Defaults to the project root when left empty.
    """
    cmd = [sys.executable, "-m", "mcp_semantic_search.index"]
    if folder:
        cmd.append(folder)
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
    )
    global _collection
    _collection = None

    if result.returncode != 0:
        return f"Reindex failed:\n{result.stderr}"
    return result.stdout or "Reindex completed."


if __name__ == "__main__":
    mcp.run()

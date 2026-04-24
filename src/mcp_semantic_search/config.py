"""Paths and model settings shared by the indexer and MCP server."""

import os

# This package: .../mcp-semantic-search/src/mcp_semantic_search/
_PACKAGE_DIR = os.path.dirname(os.path.abspath(__file__))
# Project root
ROOT_DIR = os.path.dirname(os.path.dirname(_PACKAGE_DIR))
CHROMA_DIR = os.path.join(_PACKAGE_DIR, "chroma_db")
COLLECTION_NAME = "project"
MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

# Directories to skip when walking for .md files (names only, under root)
DEFAULT_SKIP_DIR_NAMES: frozenset[str] = frozenset(
    {
        ".git",
        ".venv",
        "venv",
        "env",
        "ENV",
        "vector",  # legacy layout from community write-up
        "chroma_db",
        "__pycache__",
        "node_modules",
        ".mypy_cache",
        ".ruff_cache",
        "dist",
        "build",
        ".eggs",
        ".pytest_cache",
    }
)

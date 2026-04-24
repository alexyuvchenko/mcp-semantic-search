# mcp-semantic-search

An [MCP (Model Context Protocol)](https://modelcontextprotocol.io/) server that gives AI assistants semantic search over your project's Markdown files using local embeddings and ChromaDB.

## Features

- **Semantic search** – find relevant content by meaning, not just keywords
- **Multilingual** – powered by `paraphrase-multilingual-MiniLM-L12-v2`
- **Local & private** – all embeddings are generated and stored on your machine; no API keys or cloud calls
- **Live reindex** – call the `reindex` tool at any time to pick up new files (runs the indexer with the same Python as the MCP server)
- **MCP-compatible** – works with Claude for Desktop, Cursor, and any MCP client

## How it works

```
Your .md files  →  mcp_semantic_search.index (chunks + embeds)  →  ChromaDB
                                                                          ↑
AI assistant  ←  mcp_semantic_search.server (MCP tools)  ←  semantic_search / reindex
```

## Project structure

```
mcp-semantic-search/
├── src/mcp_semantic_search/
│   ├── __init__.py
│   ├── config.py        # paths, model name, skip-list for directory walk
│   ├── server.py        # MCP server (semantic_search + reindex tools)
│   ├── index.py         # Indexing – walks .md files and builds ChromaDB
│   └── chroma_db/       # created on first index (gitignored)
├── tests/
├── pyproject.toml
├── .mcp.json            # MCP server config template
├── .gitignore
└── README.md
```

## Quick start

### 1. Create and activate a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 2. Install this project (editable install recommended)

```bash
pip install -e ".[dev]"
```

This registers the `mcp_semantic_search` package so `python -m mcp_semantic_search.index` and `python -m mcp_semantic_search.server` work from any working directory.

### 3. Index your Markdown files

The indexer walks the target folder (skipping `.git`, `.venv`, `chroma_db`, `node_modules`, etc.) and indexes every `.md` file it finds.

```bash
# index the project root (default)
python -m mcp_semantic_search.index

# index a specific folder
python -m mcp_semantic_search.index /path/to/your/docs
```

### 4. Register the MCP server

After `pip install -e .` in that venv, point your client at the module (not a bare script path):

```json
{
  "mcpServers": {
    "project-search": {
      "command": "/path/to/mcp-semantic-search/.venv/bin/python3",
      "args": ["-m", "mcp_semantic_search.server"]
    }
  }
}
```

**Without** an editable install, set `PYTHONPATH` to the `src` directory and use the same `-m` invocation, for example:

```json
{
  "mcpServers": {
    "project-search": {
      "command": "/path/to/mcp-semantic-search/.venv/bin/python3",
      "args": ["-m", "mcp_semantic_search.server"],
      "env": {
        "PYTHONPATH": "/path/to/mcp-semantic-search/src"
      }
    }
  }
}
```

Then add this config to your MCP client (for example merge into `~/.cursor/mcp.json` for Cursor, or `claude_desktop_config.json` for Claude Desktop).

### 5. Use the tools

| Tool | Description |
|---|---|
| `semantic_search(query, n_results)` | Search the knowledge base by meaning |
| `reindex(folder)` | Re-crawl and re-index `.md` files; `folder` is optional (defaults to project root) |

## Configuration

Defaults live in `src/mcp_semantic_search/config.py` (and mirrored where needed for the server):

| Constant | Default | Description |
|---|---|---|
| `MODEL_NAME` | `paraphrase-multilingual-MiniLM-L12-v2` | Sentence-transformer model |
| `CHROMA_DIR` | `src/mcp_semantic_search/chroma_db/` | ChromaDB storage path |
| `chunk_size` | `500` | Target size in **characters** per chunk |
| `overlap_words` | `50` | When splitting, carry over the last **50 words** into the next chunk |

Search results report Chroma **cosine distance** and a derived **match score** (rough 0–100%, higher is closer), since raw distance is easier to misread than a single “relevance percent”.

## Security

- All embedding and storage are **local**. There are no outbound calls for search or indexing beyond optional **Hugging Face Hub** downloads when the sentence-transformers model is first loaded.
- `reindex` runs only the bundled indexer module with `sys.executable` (the same interpreter as the MCP server).

## Requirements

- Python 3.10 or newer
- See `pyproject.toml` for dependency pins

## Development

```bash
pip install -e ".[dev]"
pytest
```

## Acknowledgments

The approach (ChromaDB + sentence-transformers + FastMCP for markdown semantic search) was [described in a community write-up on DOU.ua](https://dou.ua/forums/topic/58301/). This repository packages and extends that idea with a proper `src` layout, configurable skip-lists, safer reindexing, clearer scoring, tests, and metadata. If you build on this project, consider crediting both this repo and the original article as appropriate.

## License

MIT — see [LICENSE](LICENSE).

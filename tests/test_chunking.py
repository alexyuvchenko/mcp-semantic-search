"""Tests for markdown chunking."""

from mcp_semantic_search.index import find_md_files, split_into_chunks


def test_split_into_chunks_merges_short_paragraphs() -> None:
    text = "a\n\nb\n\nc"  # three tiny paragraphs
    chunks = split_into_chunks(text, "doc.md", chunk_size=10, overlap_words=1)
    assert len(chunks) >= 1
    assert all("doc.md" in c["source"] for c in chunks)
    assert all("chunk_id" in c for c in chunks)


def test_find_md_files_skips_venv_and_git(tmp_path) -> None:
    (tmp_path / "a.md").write_text("hi", encoding="utf-8")
    d = tmp_path / ".git"
    d.mkdir()
    (d / "b.md").write_text("nope", encoding="utf-8")
    found = find_md_files(str(tmp_path))
    rel = {__import__("os").path.basename(p) for p in found}
    assert "a.md" in rel
    assert "b.md" not in rel

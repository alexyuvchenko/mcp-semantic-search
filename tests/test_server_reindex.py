"""Smoke tests for reindex using the current interpreter."""

import sys
from unittest import mock

from mcp_semantic_search import server as srv


def test_reindex_uses_module_invocation() -> None:
    with mock.patch("mcp_semantic_search.server.subprocess.run") as run:
        run.return_value = mock.MagicMock(returncode=0, stdout="ok", stderr="")
        srv._collection = object()  # cache set; reindex must clear
        out = srv.reindex()
        run.assert_called_once()
        (args, _kwargs) = run.call_args
        assert args[0][0] == sys.executable
        assert args[0][1:3] == ["-m", "mcp_semantic_search.index"]
        assert "ok" in out
        assert srv._collection is None
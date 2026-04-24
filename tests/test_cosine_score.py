import pytest

from mcp_semantic_search.server import _cosine_score_percent


@pytest.mark.parametrize(
    "distance,expected",
    [
        (0.0, 100.0),
        (1.0, 50.0),
        (2.0, 0.0),
    ],
)
def test_cosine_score_mapping(distance: float, expected: float) -> None:
    assert _cosine_score_percent(distance) == expected

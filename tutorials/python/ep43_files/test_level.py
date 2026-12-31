import pytest

from grades import level


@pytest.mark.parametrize("score, want", [
    (100, "及格"),
    (60, "及格"),
    (59, "不及格"),
    (0, "不及格"),
])
def test_level(score, want):
    assert level(score) == want

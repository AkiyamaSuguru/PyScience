import pytest

from grades import level


def test_bad_score():
    with pytest.raises(ValueError):
        level(120)

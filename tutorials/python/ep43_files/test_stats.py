import pytest

from stats import spread


def test_spread():
    assert spread([85, 92, 78]) == 14


def test_one_score():
    assert spread([90]) == 0


def test_empty():
    with pytest.raises(ValueError):
        spread([])

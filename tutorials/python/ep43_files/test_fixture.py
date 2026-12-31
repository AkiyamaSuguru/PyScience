import pytest

from grades import average


@pytest.fixture
def scores():
    return [85, 92, 78]


def test_average(scores):
    assert average(scores) == 85


def test_best(scores):
    assert max(scores) == 92

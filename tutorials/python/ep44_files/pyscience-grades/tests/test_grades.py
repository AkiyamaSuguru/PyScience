import pytest

from pyscience_grades import average, level


def test_average():
    assert average([80, 90]) == 85


def test_pass_line():
    assert level(60) == "及格"


def test_bad_score():
    with pytest.raises(ValueError):
        level(120)

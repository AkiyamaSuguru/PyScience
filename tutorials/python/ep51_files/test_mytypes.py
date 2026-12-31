import pytest

from mytypes import MyDict, MyList

def test_list():
    mine, real = MyList(), []
    for i in range(1000):
        mine.append(i * i)
        real.append(i * i)
    assert list(mine) == real

def test_dict():
    mine = MyDict()
    for i in range(1000):
        mine[f"键{i}"] = i
    assert len(mine) == 1000
    assert all(mine[f"键{i}"] == i for i in range(1000))

def test_missing():
    with pytest.raises(KeyError):
        MyDict()["没有"]

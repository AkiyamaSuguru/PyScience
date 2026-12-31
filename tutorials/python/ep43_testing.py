# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 43 集：让代码自己检查自己：assert、pytest 与单元测试

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 43 集：让代码自己检查自己：
# assert、pytest 与单元测试
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# assert：最简单的检查
# 先在笔记本里，写一个求平均分的函数。assert，是断言，意思是：我敢肯定，后面这个条件是对的。
# %% [1]
def average(scores):
    return sum(scores) / len(scores)

assert average([80, 90]) == 85
assert average([100]) == 100

# 故意写错一个：报错了，叫 AssertionError。逗号后面，可以加一句说明，
# 报错的时候会一起显示。
# %% [2]
# assert average([80, 90]) == 90, "平均分算得不对"

# 第一个测试
# 最常用的测试工具，叫 pytest，是别人写的库。在项目文件夹里，用 uv add 装上；
# --dev 的意思是：只在开发的时候需要，用你代码的人，不用装它。
# 终端：
# ```text
# $ uv add --dev pytest
# Installed 3 packages in 11ms
#  + iniconfig==2.3.1
#  + pluggy==1.7.0
#  + pytest==9.2.0
# ```
# 新建一个文件，grades.py，和上一集差不多：一个求平均分的函数；一个判断等级的函数。里面，
# 藏着一个小错误，你看出来了吗？
# 文件 `grades.py`：
# ```python
# pass_line = 60
# def average(scores):
#     return sum(scores) / len(scores)
# def level(score):
#     return "及格" if score > pass_line else "不及格"
# ```
# 再新建一个文件，放测试：名字用 test_ 开头；从 grades 里，把要测的函数导入进来；
# 每个测试是一个函数，名字也用 test_ 开头，里面写 assert。
# 文件 `test_grades.py`：
# ```python
# from grades import average, level
# def test_average():
#     assert average([80, 90]) == 85
# def test_pass_line():
#     assert level(60) == "及格"
# ```
# 读懂失败报告
# 在终端里运行：uv run pytest。它自己找到了测试文件，和里面的两个测试。
# 终端：
# ```text
# $ uv run pytest
# ========================= test session starts ==========================
# collected 2 items
# test_grades.py .F                                                [100%]
# …
# ____________________________ test_pass_line ____________________________
#     def test_pass_line():
# >       assert level(60) == "及格"
# E       AssertionError: assert '不及格' == '及格'
# E         - 及格
# E         + 不及格
# …
# ======================= short test summary info ========================
# FAILED test_grades.py::test_pass_line - AssertionError: assert '不及...
# ===================== 1 failed, 1 passed in 0.04s ======================
# ```
# 改好它，顺便加一个检查：分数不在 0 到 100 之间，就报错。
# 文件 `grades.py`：
# ```python
# pass_line = 60
# def average(scores):
#     return sum(scores) / len(scores)
# def level(score):
#     if not 0 <= score <= 100:
#         raise ValueError(f"分数 {score} 不对")
#     return "及格" if score >= pass_line else "不及格"
# ```
# 再运行一次：两个点，2 passed，都通过了。以后每次改了代码，都跑一遍，几秒钟，
# 就知道有没有弄坏。
# 终端：
# ```text
# $ uv run pytest -q
# ..                                                               [100%]
# 2 passed in 0.01s
# ```
# 应该报错的情况
# 分数是 120，应该报错。“应该报错”，怎么测？用 pytest.raises，它是第 40
# 集讲过的上下文管理器：
# 文件 `test_errors.py`：
# ```python
# import pytest
# from grades import level
# def test_bad_score():
#     with pytest.raises(ValueError):
#         level(120)
# ```
# 运行。只想跑一个文件，就把文件名写在后面。
# 终端：
# ```text
# $ uv run pytest -q test_errors.py
# .                                                                [100%]
# 1 passed in 0.00s
# ```
# 一次测很多组数据
# 要查的情况很多：100 分，60 分，59 分，0 分。写四个几乎一样的函数，太啰嗦了。用
# parametrize，参数化，它是一个装饰器，第 17 集讲过：
# 文件 `test_level.py`：
# ```python
# import pytest
# from grades import level
# @pytest.mark.parametrize("score, want", [
#     (100, "及格"),
#     (60, "及格"),
#     (59, "不及格"),
#     (0, "不及格"),
# ])
# def test_level(score, want):
#     assert level(score) == want
# ```
# 运行：一个函数，四组数据，算四个测试。
# 终端：
# ```text
# $ uv run pytest -q test_level.py
# ....                                                             [100%]
# 4 passed in 0.02s
# ```
# 还有一种常见的麻烦：好几个测试，要用同样的数据。写一个函数，交出这份数据，上面加上
# @pytest.fixture。fixture，就是事先准备好的东西。
# 文件 `test_fixture.py`：
# ```python
# import pytest
# from grades import average
# @pytest.fixture
# def scores():
#     return [85, 92, 78]
# def test_average(scores):
#     assert average(scores) == 85
# def test_best(scores):
#     assert max(scores) == 92
# ```
# 运行：两个都通过。
# 终端：
# ```text
# $ uv run pytest -q test_fixture.py
# ..                                                               [100%]
# 2 passed in 0.01s
# ```
# 深入一层：自己写一个迷你 pytest
# 深入一层：pytest 是怎么找到测试，又怎么知道对不对的？我们用学过的东西，自己写一个。
# 先写三个测试，中间那个故意写错：
# %% [3]
def test_one():
    assert average([80, 90]) == 85

def test_two():
    assert average([1, 2]) == 2

def test_three():
    assert average([7]) == 7

# 然后，看一遍所有的全局名字，globals 第 4 集讲过；名字用 test_ 开头，
# 而且能调用的，就是测试；运行它，抛出 AssertionError，就是失败；没有出错，走
# else，就是通过。
# %% [4]
for name, f in list(globals().items()):
    if name.startswith("test_") and callable(f):
        try:
            f()
        except AssertionError:
            print(name, "失败")
        else:
            print(name, "通过")

# 标准库里的两个
# 标准库里，也有一个测试工具，叫 unittest。同样的测试，要写成一个类，继承
# TestCase；检查相等，不用 assert，用它的方法 assertEqual。
# 文件 `test_unit.py`：
# ```python
# import unittest
# from grades import average, level
# class TestGrades(unittest.TestCase):
#     def test_average(self):
#         self.assertEqual(average([80, 90]), 85)
#     def test_bad_score(self):
#         with self.assertRaises(ValueError):
#             level(120)
# ```
# 运行：python -m unittest，-m 的意思是，把一个模块当程序来运行。能用，
# 不用安装；只是写起来长一些。很多老项目用它，pytest 也认识这种写法。
# 终端：
# ```text
# $ uv run python -m unittest test_unit.py
# ..
# ----------------------------------------------------------------------
# Ran 2 tests in 0.005s
# OK
# ```
# 还有一个更小的，叫 doctest：调用 testmod，它就把说明文字里的例子，
# 三个大于号开头的，真的运行一遍，看结果是不是和写的一样。
# %% [5]
import doctest

def half(x):
    """求一半。

    >>> half(10)
    5.0
    """
    return x / 2

print(doctest.testmod())

# 四个常见坑
# 坑一：比较小数，直接用两个等号。第 7 集讲过，0.1 加 0.2，不等于 0.3。在
# pytest 里，用 approx，约等于。
# 文件 `test_float.py`：
# ```python
# import pytest
# def test_sum():
#     assert 0.1 + 0.2 == pytest.approx(0.3)
# ```
# 终端：
# ```text
# $ uv run pytest -q test_float.py
# .                                                                [100%]
# 1 passed in 0.01s
# ```
# 坑三：用 assert 检查用户的输入。Python 运行的时候，加一个 -O，所有的
# assert 都会被跳过！
# 文件 `check.py`：
# ```python
# assert 1 == 2, "不会走到下面"
# print("走到了这里")
# ```
# 终端：
# ```text
# $ python -O check.py
# 走到了这里
# ```
# 练一练
# 练习：上一集的 spread，求最高和最低的差。给它写三个测试：普通的一组；只有一个数，
# 差应该是 0；空的列表，应该报 ValueError。先暂停，写一写。
# 文件 `stats.py`：
# ```python
# def highest(scores):
#     return max(scores)
# def spread(scores):
#     return max(scores) - min(scores)
# ```
# 三个测试：前两个用 assert，最后一个，用 pytest.raises。
# 文件 `test_stats.py`：
# ```python
# import pytest
# from stats import spread
# def test_spread():
#     assert spread([85, 92, 78]) == 14
# def test_one_score():
#     assert spread([90]) == 0
# def test_empty():
#     with pytest.raises(ValueError):
#         spread([])
# ```
# 空列表为什么会报错？因为 max 拿到空的，自己就会抛出 ValueError。运行：
# 三个都通过。
# 终端：
# ```text
# $ uv run pytest -q test_stats.py
# ...                                                              [100%]
# 3 passed in 0.01s
# ```

# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 39 集：出错了怎么办：异常与回溯

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 39 集：出错了怎么办：异常与回溯
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 读懂红字：从下往上
# 先故意弄出一个错误。一个函数，把文字变成数；另一个函数，把它们加起来。第二个成绩，
# 写成了汉字的“八十”。
# %% [1]
def parse(text):
    return int(text)

def total(rows):
    return parse(rows[0]) + parse(rows[1])

# total(["85", "八十"])

# 接住错误：try 与 except
# 用户输入的东西，经常会出错。我们不想让整个程序停下来，而是想说：试试看，不行的话，就这样处理。
# %% [2]
def parse(text):
    try:
        return int(text)
    except ValueError as e:
        print("跳过：", e)
        return None

print(parse("85"))
print(parse("八十"))

# 刚才表里的几种错误，现在可以一次看个遍了。每一个小函数，做一件会出错的事；挨个试，接住，
# 打印它的类型和原因。这里写 Exception，是“所有普通错误”的意思，等一下细讲。
# %% [3]
tests = [
    lambda: int("八十"),
    lambda: "1" + 1,
    lambda: {"小明": 85}["小华"],
    lambda: [1, 2][5],
    lambda: 1 / 0,
    lambda: score_x,
]
for f in tests:
    try:
        f()
    except Exception as e:
        print(type(e).__name__, "→", e)

# 可以写好几个 except，不同的错误，不同的办法。从上往下找，第一个对得上的，就用它。
# %% [4]
d = {"小明": "85", "小红": "八十"}

def score_of(name):
    try:
        return int(d[name])
    except KeyError:
        return "没有这个人"
    except ValueError:
        return "成绩写错了"

print(score_of("小明"), score_of("小红"), score_of("小华"))

# else 与 finally
# 还有两个可以选的部分。else：没有出错，才运行；finally：不管有没有出错，都要运行，
# 常用来收拾东西。
# %% [5]
def divide(a, b):
    try:
        r = a / b
    except ZeroDivisionError:
        print("除数是 0")
    else:
        print("结果是", r)
    finally:
        print("收拾完毕")

divide(10, 4)
divide(10, 0)

# 主动报错
# 第 35 集用过 raise：发现不对，主动报错。我们还可以定义自己的错误类型：继承一个现成的，
# 里面什么都不用写。
# %% [6]
class ScoreError(ValueError):
    """成绩不在 0 到 100 之间。"""

def check(score):
    if not 0 <= score <= 100:
        raise ScoreError(f"分数 {score} 不对")
    return score

# check(120)

# 有时候，一个错误是另一个引起的。用 raise … from e，把原来的错误接在后面，
# 看回溯的人，两个都能看到。
# %% [7]
def load(text):
    try:
        return check(int(text))
    except ValueError as e:
        raise RuntimeError("这一行读不了") from e

try:
    load("八十")
except RuntimeError as e:
    print(e, "←", repr(e.__cause__))

# 还可以在错误上加一句说明，再继续往外抛：add_note，加说明；单独写一个 raise，
# 意思是“把刚才接住的，原样再抛出去”。
# %% [8]
# try:
#     check(-5)
# except ScoreError as e:
#     e.add_note("在第 3 行")
#     raise

# 深入一层：异常也是对象
# 异常自己，也是对象，有类型，类型之间有继承关系。看看 ZeroDivisionError
# 的家谱：
# %% [9]
print([c.__name__ for c in ZeroDivisionError.__mro__])
print([c.__name__ for c in ScoreError.__mro__])
print(issubclass(KeyboardInterrupt, Exception))

# 还有一种情况：一次检查好多个，想把错误全部收集起来，一起报。用 ExceptionGroup，
# 异常组，3.11 新增的。
# %% [10]
errors = []
for s in [85, 120, -5, "九十"]:
    try:
        check(s)
    except (ScoreError, TypeError) as e:
        errors.append(e)

try:
    raise ExceptionGroup("检查结果", errors)
except* ScoreError as g:
    print("分数不对：", len(g.exceptions), "个")
except* TypeError as g:
    print("类型不对：", len(g.exceptions), "个")

# 四个常见坑
# 坑一，最严重的一个：什么类型都不写，光一个 except，再加一个 pass。
# 所有的错误都被悄悄吃掉，连变量名写错了，也看不到。
# %% [11]
try:
    print(scoers)
except:
    pass
print("好像一切正常")

# 坑四：出了 except，e 就没有了。Python 会自动把这个名字删掉。后面还想用，
# 就在里面存到另一个名字上。
# %% [12]
try:
    int("x")
except ValueError as e:
    message = str(e)

print(message)
# print(e)

# 练一练
# try 里只放一行；else 里，收下好的；最后，没有能用的，就 raise。
# %% [13]
def average(texts):
    good, bad = [], []
    for t in texts:
        try:
            x = float(t)
        except ValueError:
            bad.append(t)
        else:
            good.append(x)
    if not good:
        raise ValueError("没有一个能用的数")
    return sum(good) / len(good), bad

average(["85", "九十", "95"])

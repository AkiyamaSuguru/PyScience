# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 47 集：多个线程能同时算吗：GIL 与自由线程

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 47 集：多个线程能同时算吗：GIL 与自由线程
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 线程：一起等
# 先看等的。time.sleep(1)，什么也不做，等一秒，用它来代替下载。一个一个来，四次，
# 要四秒。
# %% [1]
import time

def wait(name):
    time.sleep(1)

start = time.perf_counter()
for name in ["甲", "乙", "丙", "丁"]:
    wait(name)
print(f"{time.perf_counter() - start:.2f} 秒")

# 现在用“线程”。一个线程，就是一条独立往下走的路线，一个程序里可以有好几条，共用同样的内存。
# Thread，造一个线程：target 是要运行的函数，args 是给它的参数，放在元组里。
# %% [2]
import threading

start = time.perf_counter()
threads = [threading.Thread(target=wait, args=(name,)) for name in "甲乙丙丁"]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(f"{time.perf_counter() - start:.2f} 秒")

# 自己管线程，有点麻烦。更常用的，是“线程池”：准备好四个线程，把任务交给它，它自己去分。
# pool.map，和第 29 集的 map 一样：对每一个，调用这个函数，结果按顺序交出来。
# 走出 with 的时候，会等全部做完。
# %% [3]
from concurrent.futures import ThreadPoolExecutor

start = time.perf_counter()
with ThreadPoolExecutor(4) as pool:
    list(pool.map(wait, ["甲", "乙", "丙", "丁"]))
print(f"{time.perf_counter() - start:.2f} 秒")

# 线程：能一起算吗
# 再看算的。写一个从头算到尾的函数，求平方和。我们把它放进一个文件，tasks.py，
# 后面你会知道为什么。
# 文件 `tasks.py`：
# ```python
# def work(n):
#     total = 0
#     for i in range(n):
#         total += i * i
#     return total
# ```
# 四份任务，一个一个来，再用四个线程，一起来。
# %% [4]
# tasks.py 在 ep47_files 文件夹里，先告诉 Python 去那里找
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "ep47_files"))

from tasks import work

start = time.perf_counter()
for i in range(4):
    work(3_000_000)
print(f"一个一个来 {time.perf_counter() - start:.2f} 秒")

start = time.perf_counter()
with ThreadPoolExecutor(4) as pool:
    list(pool.map(work, [3_000_000] * 4))
print(f"四个线程 {time.perf_counter() - start:.2f} 秒")

# 办法一：用进程
# 写法和线程池几乎一样，只要把名字换成 ProcessPoolExecutor。这一次，真的快了！
# %% [5]
# 脚本里多写一个 mp_context：默认的方式会让每个新进程把这个脚本从头再运行一遍
import multiprocessing

from concurrent.futures import ProcessPoolExecutor

start = time.perf_counter()
with ProcessPoolExecutor(4, mp_context=multiprocessing.get_context("fork")) as pool:
    list(pool.map(work, [3_000_000] * 4))
print(f"四个进程 {time.perf_counter() - start:.2f} 秒")

# 办法二：自由线程版本
# 第二个办法：把 GIL 去掉。从 3.13 起，Python 有了一个可选的版本，
# 叫“自由线程”，3.14 起正式支持。用 uv，一句命令就能装上，后面的小写 t，就是它。
# 终端：
# ```text
# $ uv python install 3.15t
# Downloading cpython-3.15.3+freethreaded-linux-x86_64-gnu (download) (32.7MiB)
#  Downloaded cpython-3.15.3+freethreaded-linux-x86_64-gnu (download)
# Installed Python 3.15.3 in 2.44s
#  + cpython-3.15.3+freethreaded-linux-x86_64-gnu (python3.15t)
# ```
# 我们写一个文件，bench.py：先问一句，现在有没有 GIL；然后和刚才一样，一个一个来，
# 再用四个线程。
# 文件 `bench.py`：
# ```python
# import sys
# import time
# from concurrent.futures import ThreadPoolExecutor
# from tasks import work
# print("有 GIL 吗？", sys._is_gil_enabled())
# start = time.perf_counter()
# for i in range(4):
#     work(3_000_000)
# print(f"一个一个来 {time.perf_counter() - start:.2f} 秒")
# start = time.perf_counter()
# with ThreadPoolExecutor(4) as pool:
#     list(pool.map(work, [3_000_000] * 4))
# print(f"四个线程 {time.perf_counter() - start:.2f} 秒")
# ```
# 先用普通的版本运行：有 GIL，四个线程，没有变快。
# 终端：
# ```text
# $ uv run bench.py
# 有 GIL 吗？ True
# 一个一个来 0.74 秒
# 四个线程 0.77 秒
# ```
# 再用自由线程版本，运行同一个文件，一个字都没有改。--python 3.15t，是换一个
# Python；--no-project，是不用这个项目的环境，免得把它改掉。
# 终端：
# ```text
# $ uv run --no-project --python 3.15t bench.py
# 有 GIL 吗？ False
# 一个一个来 0.81 秒
# 四个线程 0.21 秒
# ```
# 深入一层：两个线程改同一个数
# 深入一层：几个线程，共用同样的内存，方便，也危险。看一个例子：只剩一张票，两个人同时来买。
# %% [6]
left = 1
sold = []

def buy(name):
    global left
    if left > 0:
        time.sleep(0.1)
        left = left - 1
        sold.append(name)

threads = [threading.Thread(target=buy, args=(n,)) for n in ["甲", "乙"]]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(left, sorted(sold))

# with lock 里面的代码，同一时刻，只能有一个线程在里面，其他的，在门口等。这一次，
# 只有一个人买到了，票数是 0。
# %% [7]
lock = threading.Lock()
left = 1
sold = []

def buy(name):
    global left
    with lock:
        if left > 0:
            time.sleep(0.1)
            left = left - 1
            sold.append(name)

threads = [threading.Thread(target=buy, args=(n,)) for n in ["甲", "乙"]]
for t in threads:
    t.start()
for t in threads:
    t.join()
print(left, len(sold))

# 四个常见坑
# 坑一：没有锁，就去改共用的数。这个文件里，四个线程，各加一百万次。用自由线程版本运行，
# 应该是四百万，结果少了很多！
# 文件 `count.py`：
# ```python
# import threading
# count = 0
# def add():
#     global count
#     for i in range(1_000_000):
#         count = count + 1
# threads = [threading.Thread(target=add) for i in range(4)]
# for t in threads:
#     t.start()
# for t in threads:
#     t.join()
# print(count)
# ```
# 终端：
# ```text
# $ uv run --no-project --python 3.15t count.py
# 1316242
# ```

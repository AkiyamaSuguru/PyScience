# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 48 集：一个线程同时等很多件事：async、await 与 asyncio

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 48 集：一个线程同时等很多件事：
# async、await 与 asyncio
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# 老实的写法：三秒
# 先写一个假的“下载”，用 time.sleep 来等一秒。一个一个来，三个，三秒。
# %% [1]
import time

def download(name):
    time.sleep(1)
    return name + "的内容"

start = time.perf_counter()
results = [download(name) for name in ["甲", "乙", "丙"]]
print(results)
print(f"{time.perf_counter() - start:.2f} 秒")

# async 与 await：一秒
# 换一种写法。def 前面，加上 async，意思是：这个函数，中间可以停下来；要等的地方，写
# await，意思是：我在这里等，你们先走。等一秒，也换成 asyncio.sleep，
# 它等的时候，不占着位置。
# %% [2]
import asyncio

async def download(name):
    print(name, "开始")
    await asyncio.sleep(1)
    print(name, "好了")
    return name + "的内容"

# 这样定义出来的，叫“协程函数”。调用它，并不会运行，只会得到一个“协程”对象，和第 30
# 集的生成器很像：造好了，还没有开始走。
# %% [3]
c = download("甲")
print(type(c))

# 写 await，它才真的运行，走完以后，await 的值，就是它返回的结果。
# %% [4]

# 笔记本里可以直接写 await；脚本里要放进协程，用 asyncio.run 运行
async def cell_4():
    await c


asyncio.run(cell_4())

# 要一起跑，用 asyncio.gather，收集的意思：放进去三个协程，一起出发，等全部做完，
# 把结果按顺序放进一个列表。
# %% [5]

# 笔记本里可以直接写 await；脚本里要放进协程，用 asyncio.run 运行
async def cell_5():
    global results, start
    start = time.perf_counter()
    results = await asyncio.gather(
        download("甲"), download("乙"), download("丙"))
    print(results)
    print(f"{time.perf_counter() - start:.2f} 秒")


asyncio.run(cell_5())

# 任务组：一个出错，全部停下
# 实际用的时候，更推荐 TaskGroup，任务组，3.11 新增的。前面写的是 async
# with，就是异步版的 with：进去和出来的时候，也可以等。create_task，
# 把协程交给它，马上就开始跑。
# %% [6]

# 笔记本里可以直接写 await；脚本里要放进协程，用 asyncio.run 运行
async def cell_6():
    global a, b, tg
    async with asyncio.TaskGroup() as tg:
        a = tg.create_task(download("甲"))
        b = tg.create_task(download("乙"))

    print(a.result(), b.result())


asyncio.run(cell_6())

# 它的好处，在出错的时候：这里一个要等三秒，另一个很快就报错了。
# %% [7]
async def bad():
    await asyncio.sleep(0.1)
    raise ValueError("网址写错了")


# 笔记本里可以直接写 await；脚本里要放进协程，用 asyncio.run 运行
async def cell_7():
    global slow, start, tg
    start = time.perf_counter()
    try:
        async with asyncio.TaskGroup() as tg:
            slow = tg.create_task(asyncio.sleep(3))
            tg.create_task(bad())
    except* ValueError as group:
        print(group.exceptions)
    print(slow.cancelled(), f"{time.perf_counter() - start:.1f} 秒")


asyncio.run(cell_7())

# 超时，和异步的 for
# 等太久了怎么办？用 asyncio.timeout，里面写最多等多少秒，到了时间还没好，就抛出
# TimeoutError。
# %% [8]

# 笔记本里可以直接写 await；脚本里要放进协程，用 asyncio.run 运行
async def cell_8():
    try:
        async with asyncio.timeout(0.1):
            await download("很慢的")
    except TimeoutError:
        print("超时了，不等了")


asyncio.run(cell_8())

# 如果数据是一点一点来的呢？在 async def 里面写 yield，就是异步的生成器；用
# async for 来取，每取一个之前，都可以等，等的时候别人先走。
# %% [9]
async def pages(n):
    for i in range(1, n + 1):
        await asyncio.sleep(0.1)
        yield f"第 {i} 页"


# 笔记本里可以直接写 await；脚本里要放进协程，用 asyncio.run 运行
async def cell_9():
    global p
    async for p in pages(3):
        print(p)


asyncio.run(cell_9())

# 深入一层：自己写一个事件循环
# 先写任务：每走一步，就 yield 一次，意思是：我停一下，别人先走。
# %% [10]
def task(name, steps):
    for i in range(1, steps + 1):
        print(name, "第", i, "步")
        yield

# 再写循环，只要几行：准备一个队伍，第 26 集的 deque；从队头取出一个，让它走一步；
# 还没有走完，就排到队尾；走完了，抛出 StopIteration，就不再排队。
# %% [11]
from collections import deque

queue = deque([task("甲", 2), task("乙", 3)])
while queue:
    t = queue.popleft()
    try:
        next(t)
        queue.append(t)
    except StopIteration:
        pass

# 四个常见坑
# 坑一：忘了写 await。只得到一个协程对象，里面的代码，根本没有运行。在脚本里，Python
# 还会警告你：从来没有等过它。这里用 close 把它关掉。
# %% [12]
x = download("甲")
print(type(x))
x.close()

# 坑二：在协程里，用了会卡住的函数。time.sleep，不会交还控制权，整个循环都被它卡住，
# 三个又变成三秒。
# %% [13]
async def blocking():
    time.sleep(1)


# 笔记本里可以直接写 await；脚本里要放进协程，用 asyncio.run 运行
async def cell_13():
    global start
    start = time.perf_counter()
    await asyncio.gather(blocking(), blocking(), blocking())
    print(f"{time.perf_counter() - start:.2f} 秒")


asyncio.run(cell_13())

# 实在要用这样的函数，就交给 asyncio.to_thread，它把函数放进另一个线程里去做，
# 不卡住循环。又回到一秒了。
# %% [14]

# 笔记本里可以直接写 await；脚本里要放进协程，用 asyncio.run 运行
async def cell_14():
    global i, start
    start = time.perf_counter()
    await asyncio.gather(*[asyncio.to_thread(time.sleep, 1) for i in range(3)])
    print(f"{time.perf_counter() - start:.2f} 秒")


asyncio.run(cell_14())

# 坑三：在笔记本里，用 asyncio.run，会报错。因为笔记本自己，
# 已经有一个事件循环在运行了，所以笔记本里，直接写 await 就行。
# %% [15]
c = download("甲")
# asyncio.run(c)

# 写成 .py 脚本的时候，正好相反：不能在最外面写 await，要写一个 main，用
# asyncio.run 来开始。
# 文件 `app.py`：
# ```python
# import asyncio
# async def main():
#     await asyncio.sleep(0.1)
#     print("做完了")
# asyncio.run(main())
# ```
# 终端：
# ```text
# $ uv run app.py
# 做完了
# ```
# 练一练
# 菜先好，然后是汤，最后是饭；总共 0.3 秒，就是最慢的那一个。
# %% [16]
async def cook(name, seconds):
    await asyncio.sleep(seconds)
    print(name, "好了")


# 笔记本里可以直接写 await；脚本里要放进协程，用 asyncio.run 运行
async def cell_16():
    global start
    start = time.perf_counter()
    await asyncio.gather(cook("饭", 0.3), cook("汤", 0.2), cook("菜", 0.1))
    print(f"{time.perf_counter() - start:.1f} 秒")


asyncio.run(cell_16())

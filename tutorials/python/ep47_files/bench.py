import sys
import time
from concurrent.futures import ThreadPoolExecutor

from tasks import work

print("有 GIL 吗？", sys._is_gil_enabled())

start = time.perf_counter()
for i in range(4):
    work(3_000_000)
print(f"一个一个来 {time.perf_counter() - start:.2f} 秒")

start = time.perf_counter()
with ThreadPoolExecutor(4) as pool:
    list(pool.map(work, [3_000_000] * 4))
print(f"四个线程 {time.perf_counter() - start:.2f} 秒")

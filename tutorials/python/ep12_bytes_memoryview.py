# SPDX-License-Identifier: GPL-3.0-or-later
"""PyScience · Python 系列 第 12 集：直接处理字节：bytes、bytearray 与不复制的 memoryview

和视频里的笔记本一一对应。推荐直接打开同名的 .ipynb 笔记本逐格运行。
``# %%`` 把代码分成单元格，可以在 VS Code、PyCharm 里逐格运行，也可以逐格复制进 Jupyter 笔记本。
注意：笔记本会自动显示一格最后一行的值；作为普通脚本运行时不会自动显示。
故意演示报错的语句写成了注释，想看报错就打开笔记本，或者去掉注释运行。
版本：Python 3.15.3。Copyright (C) 2026 AkiyamaSuguru (PyScience)
"""

# PyScience · Python 系列 第 12 集：直接处理字节：
# bytes、bytearray 与不复制的 memoryview
# 按 Shift+Enter 从上到下逐格运行。所有输出都来自 Python
# 3.15.3（Linux）。内存地址、计时这类数字每台电脑都不同。
# bytes：一排 0 到 255 的整数
# 第 10 集见过 bytes，文字编码以后，得到的就是它。也可以直接写：引号前面加一个 b。
# 引号里只能写英文、数字这些 ASCII 字符；写不出来的字节，用反斜杠 x。
# %% [1]
data = b"abc"
print(data, len(data))
print(b"\x00\xff")

# 它看起来像字符串，可是取出一个元素，得到的不是字母 a，而是整数 97！因为它本来就是一排整数，
# 每个都在 0 到 255 之间，只是为了方便看，能显示成字母的就显示成字母。
# %% [2]
data[0]

# %% [3]
list(data)

# 切片得到的还是 bytes。要注意这个区别：取一个，是整数；取一段，哪怕只有一个，也是
# bytes。
# %% [4]
print(data[0])
print(data[0:1])

# 字节不能改。想改第一个字节，直接报错，和字符串一样。
# %% [5]
# data[0] = 65

# 想看清楚每个字节是什么，用 hex，括号里写一个空格，就用空格隔开。每两位十六进制，
# 就是一个字节。fromhex 反过来，从十六进制造出字节。
# %% [6]
print("PyScience".encode().hex(" "))
print(bytes.fromhex("50 79"))

# 字符串的很多方法，bytes 也有，比如 split、replace、startswith，
# 不过括号里也要写成字节。用 for 一个个取出来，得到的同样是整数。
# %% [7]
print(b"a,b".split(b","))
for n in b"Hi":
    print(n)

# bytearray：可以改的字节
# 如果要反复修改，就用 bytearray，可以理解为“能改的 bytes”。换掉一个字节，
# 放进去的是整数 65，也就是大写的 A；还可以在后面添加。
# %% [8]
buf = bytearray(b"abc")
buf[0] = 65
buf.extend(b"123")
buf

# 攒好以后，常常要变成一个不能改的 bytes 交出去，同时把自己清空，准备装下一批。3.15
# 新增了 take_bytes，一步做完：取出全部内容，自己变空。
# %% [9]
done = buf.take_bytes()
print(done)
print(buf)

# 什么时候会用到它？比如从网络上接收一个大文件，数据是一小块一小块来的。如果用 bytes
# 一次次相加，每次都要把前面的全部抄一遍，和上一集拼接字符串是同样的问题；用 bytearray
# 在后面添加，就不用反复抄。
# %% [10]
buf = bytearray()
for block in [b"Py", b"Sci", b"ence"]:
    buf.extend(block)
buf.take_bytes()

# 整数和字节：大端与小端
# 一个字节最多到 255。那 1000 怎么存？用两个字节：1000 等于 3 乘以 256，
# 再加 232。所以一个字节写 3，一个字节写 232。
# %% [11]
divmod(1000, 256)

# 用代码试一下。to_bytes 是整数的方法，括号里写用几个字节，再写顺序。两个结果，
# 正好反过来。整数外面加一对括号，是为了不让那个点被当成小数点。
# %% [12]
print((1000).to_bytes(2, "big"))
print((1000).to_bytes(2, "little"))

# 还原的时候，顺序必须一致。用大端还原，是 1000；如果弄错成小端，就成了 59395，
# 而且不会报错。所以，读别人的数据，一定要先查清楚它是大端还是小端。
# %% [13]
raw = (1000).to_bytes(2, "big")
print(int.from_bytes(raw, "big"))
print(int.from_bytes(raw, "little"))

# 深入一层：memoryview 开一扇窗
# 深入一层：回到开头的问题。这里有一千万个字节，用普通切片，从第二个开始取到最后，Python
# 会新造一个对象，把后面的内容全部复制一遍。
# %% [14]
import sys

big = bytes(10_000_000)
part = big[1:]
print(sys.getsizeof(part))

# 看一下代码。view 只有 184 个字节，切片以后，还是 184 个字节，而且它的 obj
# 属性，指的就是原来那个对象。
# %% [15]
view = memoryview(big)
sub = view[1:]
print(sys.getsizeof(view), sys.getsizeof(sub))
print(len(sub), sub.obj is big)

# 各切一百次，比一比时间。普通切片，要复制一百遍；开窗，几乎不花时间。数据越大，差别越大。
# %% [16]
import time

start = time.perf_counter()
for i in range(100):
    x = big[1:]
print(time.perf_counter() - start)

start = time.perf_counter()
for i in range(100):
    x = view[1:]
print(time.perf_counter() - start)

# 如果原来的对象可以改，透过窗户，也能改到它，因为窗里窗外，本来就是同一块内存。这就是理念二：
# 多个名字，可以通向同一份数据。
# %% [17]
buf = bytearray(b"abcdef")
view = memoryview(buf)
view[0] = 90
buf

# 最后，真的需要一份独立的数据时，用 tobytes 复制出来。
# %% [18]
view[1:4].tobytes()

# 三个常见坑
# 坑一：文字和字节，看起来一样，其实不相等。b 引号 abc，和引号 abc，比较的结果是
# False，而且不会报错。从文件或网络读到的往往是字节，要先 decode，再比较。
# %% [19]
print(b"abc" == "abc")
print(b"abc".decode() == "abc")

# 坑二：窗户开着的时候，原来的对象不能改变大小。想添加一个字节，就报错 BufferError，
# 因为一旦搬了家，窗户就对着空地了。用完窗户，调用 release 关上它，就可以了。
# %% [20]
# buf.append(33)

# %% [21]
view.release()
buf.append(33)
buf

# 坑三：每个字节，只能放 0 到 255。放 256 就报错，需要更大的数，就用刚才的
# to_bytes，拆成几个字节。
# %% [22]
# bytes([256])

# 练一练：读出图片的宽和高
# 最后做一道真实的小练习。PNG 图片的开头，是固定的格式：前 8 个字节，是标记；从位置 16
# 开始，4 个字节是宽，再 4 个字节是高，都是大端。
# %% [23]
head = bytes.fromhex(
    "89504e470d0a1a0a 0000000d49484452 00000780 00000438")
len(head)

# 先暂停，想一想怎么取出宽和高。答案是：用切片取出 4 个字节，再用 from_bytes，
# 按大端变成整数。1920 乘 1080，正是一张全高清图片。第 1 到第 3 个位置，
# 正好是字母 PNG。
# %% [24]
print(int.from_bytes(head[16:20], "big"))
print(int.from_bytes(head[20:24], "big"))
print(head[1:4])

# PyScience · Python 系列 配套代码

Python 系列是 PyScience 的子系列视频教程：从零开始讲清 Python 这门语言——对象和引用、
基本类型和内置数据结构、函数、迭代、面向对象、常用标准库，再打开解释器看它怎样执行代码、
怎样管理内存，最后带着实战经验回到设计哲学。这里放每一集视频里演示的全部代码。

- 每一集都是自包含的：视频里当场敲出的代码原样放在这里，不依赖任何额外的文件或函数；
- 每集提供一个 Jupyter 笔记本（`.ipynb`，带运行结果）和一个同内容的脚本（`.py`，用 `# %%` 分成单元格）；
- 代码在 **Python 3.15.3**（Linux）上实际运行过，视频里的输出都是真实结果。
  内存地址、版本构建信息这类数字和电脑有关，会和视频里不同。

## 运行

第 1 集讲了用 uv 准备环境的完整步骤。准备好之后，在项目文件夹里：

```bash
uv run jupyter lab
```

然后在 JupyterLab 里打开对应的笔记本，按 Shift+Enter 逐格运行。

## 各集

| 集 | 标题 | 文件 |
|---|---|---|
| 1 | Python 是什么：从一行代码到运行结果 | `ep01_what_is_python.ipynb` / `.py` |
| 2 | 设计哲学初见：Python 背后的四个基本想法 | `ep02_design_ideas.ipynb` / `.py` |
| 3 | 每个值都是一个“对象”：身份、类型与值 | `ep03_objects.ipynb` / `.py` |
| 4 | 名字与赋值：变量不是盒子，是贴在对象上的标签 | `ep04_names_assignment.ipynb` / `.py` |
| 5 | 能改与不能改：改了 b，a 为什么也变了（可变与不可变） | `ep05_mutable_immutable.ipynb` / `.py` |
| 6 | 整数：为什么 Python 的整数不会溢出 | `ep06_integers.ipynb` / `.py` |
| 7 | 小数：0.1 + 0.2 为什么不等于 0.3（浮点数与复数） | `ep07_floats.ipynb` / `.py` |
| 8 | 真与假、空值 None 与比较 | `ep08_truth_none.ipynb` / `.py` |
| 9 | 让程序做判断和重复：if、while、for 与 match | `ep09_flow_control.ipynb` / `.py` |
| 10 | 文字在电脑里怎么存：字符编号与 UTF-8 编码（字符串上） | `ep10_strings_unicode.ipynb` / `.py` |
| 11 | 处理文字：字符串的常用方法与格式化（字符串下） | `ep11_string_methods.ipynb` / `.py` |
| 12 | 直接处理字节：bytes、bytearray 与不复制的 memoryview | `ep12_bytes_memoryview.ipynb` / `.py` |
| 13 | 按规则找文字：正则表达式 | `ep13_regex.ipynb` / `.py` |
| 14 | 函数（上）：把一段代码打包——定义、参数与返回值 | `ep14_functions_basics.ipynb` / `.py` |
| 15 | 函数（中）：名字在哪里找——作用域与闭包 | `ep15_scope_closure.ipynb` / `.py` |
| 16 | 函数（下）：函数也能当数据用——高阶函数、lambda 与递归 | `ep16_functions_as_objects.ipynb` / `.py` |
| 17 | 装饰器：不改函数本身，给它加上新功能 | `ep17_decorators.ipynb` / `.py` |
| 18 | 列表（上）：能装任何东西的有序容器 | `ep18_list_basics.ipynb` / `.py` |
| 19 | 列表（下）：列表在内存里怎么存，为什么有的操作快有的慢 | `ep19_list_internals.ipynb` / `.py` |
| 20 | 元组：不能改的序列，与一次拆开多个值（解包） | `ep20_tuple_unpacking.ipynb` / `.py` |
| 21 | 按位置取数据：索引、切片与 range | `ep21_slicing_range.ipynb` / `.py` |
| 22 | 复制的三种程度：赋值、浅拷贝与深拷贝 | `ep22_copy.ipynb` / `.py` |
| 23 | 字典（上）：用名字（键）找数据 | `ep23_dict_basics.ipynb` / `.py` |
| 24 | 字典（下）：字典为什么这么快——哈希表 | `ep24_hash_table.ipynb` / `.py` |
| 25 | 集合：去重与交并差，以及不能改的 frozendict | `ep25_sets_frozendict.ipynb` / `.py` |
| 26 | 标准库里的专用容器：队列、计数器、默认字典与带名字的元组 | `ep26_collections.ipynb` / `.py` |
| 27 | 怎样选对数据结构：数据变多时谁会变慢（时间复杂度） | `ep27_choose_structure.ipynb` / `.py` |
| 28 | 一行造出列表、字典与集合：推导式 | `ep28_comprehensions.ipynb` / `.py` |
| 29 | for 循环背后发生了什么：可迭代对象与迭代器 | `ep29_iterators.ipynb` / `.py` |
| 30 | 要一个算一个：生成器 | `ep30_generators.ipynb` / `.py` |
| 31 | 自己定义一种数据类型：类与对象 | `ep31_classes.ipynb` / `.py` |
| 32 | 一个类怎样借用另一个类：继承、查找顺序（MRO）与 super | `ep32_inheritance.ipynb` / `.py` |
| 33 | 让自己的类型支持打印、比较和 +、*：特殊方法（上） | `ep33_special_methods.ipynb` / `.py` |
| 34 | 让自己的类型支持 len、索引、for 和调用：特殊方法（下） | `ep34_containers.ipynb` / `.py` |
| 35 | 点号背后发生了什么：property、描述器与 __slots__ | `ep35_attributes.ipynb` / `.py` |
| 36 | 少写重复代码：dataclass、枚举与类型提示 | `ep36_dataclass.ipynb` / `.py` |
| 37 | 把“该有哪些方法”写成约定：抽象基类与 Protocol | `ep37_abc_protocol.ipynb` / `.py` |
| 38 | 类本身也是对象：type 与元类入门 | `ep38_metaclass.ipynb` / `.py` |
| 39 | 出错了怎么办：异常与回溯 | `ep39_exceptions.ipynb` / `.py` |
| 40 | 保证收尾一定执行：with 语句与上下文管理器 | `ep40_with.ipynb` / `.py` |
| 41 | 把数据存进文件再读回来：文本、CSV、JSON 与路径 | `ep41_files.ipynb` / `.py` |
| 42 | 把代码拆成多个文件：模块、包、import 与虚拟环境 | `ep42_modules.ipynb` / `.py` |
| 43 | 让代码自己检查自己：assert、pytest 与单元测试 | `ep43_testing.ipynb` / `.py` |
| 44 | 把自己的代码做成能安装的包：pyproject.toml、构建与发布 | `ep44_packaging.ipynb` / `.py` |
| 45 | 一行代码是怎样被执行的：字节码与解释器 | `ep45_bytecode.ipynb` / `.py` |
| 46 | 对象什么时候被回收：引用计数与垃圾回收 | `ep46_memory.ipynb` / `.py` |
| 47 | 多个线程能同时算吗：GIL 与自由线程 | `ep47_threads.ipynb` / `.py` |
| 48 | 一个线程同时等很多件事：async、await 与 asyncio | `ep48_asyncio.ipynb` / `.py` |
| 49 | 实战一：学生成绩管理小程序 | `ep49_project_scores.ipynb` / `.py` |
| 50 | 实战二：《Python 之禅》词频统计 | `ep50_project_zen.ipynb` / `.py` |
| 51 | 实战三：从零实现简化版的列表和字典 | `ep51_project_containers.ipynb` / `.py` |
| 52 | 回望设计哲学（上）：方便从哪里来，坑从哪里来 | `ep52_philosophy_1.ipynb` / `.py` |
| 53 | 回望设计哲学（下）：Python 为什么慢、怎样演进、下一步学什么 | `ep53_philosophy_2.ipynb` / `.py` |

许可证：GPL-3.0-or-later。版权归 AkiyamaSuguru（PyScience）。

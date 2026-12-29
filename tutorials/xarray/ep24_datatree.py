# SPDX-License-Identifier: GPL-3.0-or-later
"""
PyScience · xarray 系列 第 24 集：DataTree：像文件夹一样组织多个 Dataset

DataTree：像文件夹一样，把好几个 Dataset 放进一棵树，按路径取用，整棵树一起计算，存成一个文
件。

在本文件夹里运行：
``uv run --with xarray --with netcdf4 --with zarr python ep24_datatree.py``
（xarray 2026.12.0，Python 3.12 及以上）。
本文件自包含：数据都在代码里直接写出，不依赖其他文件。
``# %%`` 把代码分成单元，可以在 VS Code、PyCharm 或 Jupyter 里逐段运行，
也可以逐格复制进 Jupyter 笔记本。
"""

# %% [1] 三份小数据
import xarray as xr

raw = xr.Dataset(
    {"temp": (("city", "hour"), [[1.0, 3.0, 2.0], [10.0, 14.0, 12.0]])},
    coords={"city": ["Beijing", "Shanghai"], "hour": [6, 12, 18]},
)
raw.temp.attrs["units"] = "degC"
score = xr.Dataset({"math": ("student", [90, 78])}, coords={"student": ["A01", "A02"]})
info = xr.Dataset(attrs={"title": "小例子", "note": "数据是编的"})

# %% [2] 装进一棵树
tree = xr.DataTree.from_dict({"/": info, "/raw": raw, "/score": score})
print(tree)

# %% [3] 也可以一个一个地加
tree2 = xr.DataTree(dataset=info)
tree2["raw"] = raw
tree2["score"] = score
print(tree2.identical(tree))

# %% [4] 按路径取
print(type(tree["raw"]).__name__)
print(tree["raw/temp"].values)
print(tree.groups)
print("raw/temp" in tree, "temp" in tree)

# %% [5] 再加一个节点
tree["result"] = raw.mean("hour")
print(tree.groups)
print(tree["result/temp"].values)

# %% [6] 取出普通的 Dataset
ds = tree["raw"].to_dataset()
print(type(ds).__name__, ds.sizes)

# %% [7] 子节点能看到父节点的坐标
shared = xr.Dataset(coords={"city": ["Beijing", "Shanghai"]})
daily = xr.Dataset({"tmax": ("city", [5.0, 18.0])})
monthly = xr.Dataset({"tmean": ("city", [-3.0, 6.0])})
station = xr.DataTree.from_dict({"/": shared, "/daily": daily, "/monthly": monthly})
print(station)

# %% [8] 不要继承的，只看自己的
print(list(station["daily"].to_dataset().coords))
print(list(station["daily"].to_dataset(inherit=False).coords))

# %% [9] 直接按城市选
print(float(station["daily"].to_dataset().tmax.sel(city="Shanghai")))
print(float(station["monthly/tmean"].sel(city="Shanghai")))

# %% [10] 对整棵树选
one = station.sel(city="Beijing")
print(float(one["daily/tmax"]), float(one["monthly/tmean"]))

# %% [11] 走进下一层
print(list(tree.children))
print(tree["raw"].path, tree["raw"].parent.path)

# %% [12] 整棵树一起求平均
m = tree.mean("hour")
print(m["raw/temp"].values)
print(m["score/math"].values)

# %% [13] 直接看，和取出来改
try:
    tree["raw"].dataset["temp"] = raw.temp + 1
except AttributeError as e:
    print(f"{type(e).__name__}: {e}")


# %% [14] 只处理一个 Dataset 的函数
def to_fahrenheit(ds):
    """
    把单位是 degC 的变量换成华氏度，其他变量不动。

    Parameters
    ----------
    ds : xarray.Dataset
        一个节点里的数据，可以是空的。

    Returns
    -------
    xarray.Dataset
        换算以后的数据。
    """
    out = ds.copy()
    for name in ds.data_vars:
        if ds[name].attrs.get("units") == "degC":
            out[name] = (ds[name] * 9 / 5 + 32).assign_attrs(units="degF")
    return out

# %% [15] 用到整棵树
tree_f = xr.map_over_datasets(to_fahrenheit, tree)
print(tree_f["raw/temp"].values)
print(tree_f["score/math"].values)

# %% [16] 存成一个文件，再读回来
tree.to_netcdf("tree.nc")
back = xr.open_datatree("tree.nc")
print(back.groups)
print(back.identical(tree))
back.close()

# %% [17] 只读其中一个节点
with xr.open_dataset("tree.nc", group="score") as f:
    print(f.math.values)

# %% [18] 也能存成 Zarr
tree.to_zarr("tree.zarr", mode="w", consolidated=False)
with xr.open_datatree("tree.zarr", engine="zarr", consolidated=False) as z:
    print(sorted(z.groups))

# %% [19] 子节点和父节点的标签不一样
try:
    wrong = xr.Dataset({"tmax": ("city", [1.0])}, coords={"city": ["Harbin"]})
    xr.DataTree.from_dict({"/": shared, "/daily": wrong})
except ValueError as e:
    print(f"{type(e).__name__}: {e}")

# %% [20] 路径写错
try:
    tree["raw/temperature"]
except KeyError as e:
    print(f"{type(e).__name__}: {e}")

# %% [21] 练一练
tree["result/max"] = raw.max("hour")
print(tree["result/max/temp"].values)
print([node.path for node in tree.subtree])

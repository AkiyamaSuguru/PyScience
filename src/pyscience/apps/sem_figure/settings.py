# SPDX-License-Identifier: GPL-3.0-or-later
"""
图形界面的本地设置：保存在用户目录下的一个小 JSON 文件里。

目前只记一件事：启动时是否还要弹出免责声明。

设置文件的位置：

- Windows：``%APPDATA%\\PyScience\\settings.json``
- macOS：``~/Library/Application Support/PyScience/settings.json``
- Linux：``$XDG_CONFIG_HOME/pyscience/settings.json``（默认 ``~/.config/pyscience``）

设置环境变量 ``PYSCIENCE_CONFIG_DIR`` 可以改用别的文件夹（测试时用）。
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Any

__all__ = [
    "config_dir",
    "settings_path",
    "load_settings",
    "save_settings",
    "disclaimer_hidden",
    "set_disclaimer_hidden",
]

#: 设置文件里记录“启动时不再显示免责声明”的键。
HIDE_DISCLAIMER_KEY = "hide_disclaimer"


def config_dir() -> Path:
    """
    返回保存设置的文件夹（不会自动创建）。

    Returns
    -------
    pathlib.Path
        设置文件夹的路径。环境变量 ``PYSCIENCE_CONFIG_DIR`` 优先；否则按操作系统的习惯选择。
    """
    override = os.environ.get("PYSCIENCE_CONFIG_DIR")
    if override:
        return Path(override)
    if sys.platform.startswith("win"):
        base = os.environ.get("APPDATA")
        root = Path(base) if base else Path.home() / "AppData" / "Roaming"
        return root / "PyScience"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "PyScience"
    base = os.environ.get("XDG_CONFIG_HOME")
    return (Path(base) if base else Path.home() / ".config") / "pyscience"


def settings_path() -> Path:
    """
    返回设置文件的完整路径。

    Returns
    -------
    pathlib.Path
        ``config_dir() / "settings.json"``。
    """
    return config_dir() / "settings.json"


def load_settings() -> dict[str, Any]:
    """
    读取设置。

    Returns
    -------
    dict
        设置内容。文件不存在、读不了或内容不是 JSON 对象时返回空字典，不报错。
    """
    try:
        data = json.loads(settings_path().read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def save_settings(settings: dict[str, Any]) -> bool:
    """
    保存设置（整份覆盖）。

    Parameters
    ----------
    settings : dict
        要保存的设置，必须能转成 JSON。

    Returns
    -------
    bool
        保存成功返回 True；文件夹没有写权限等情况返回 False，不报错。
    """
    path = settings_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError:
        return False
    return True


def disclaimer_hidden() -> bool:
    """
    用户是否选了“启动时不再显示免责声明”。

    Returns
    -------
    bool
        选过返回 True；从没选过或设置读不了时返回 False（也就是照常弹出）。
    """
    return bool(load_settings().get(HIDE_DISCLAIMER_KEY, False))


def set_disclaimer_hidden(hidden: bool) -> bool:
    """
    记住启动时是否还要弹出免责声明，其他设置保持不变。

    Parameters
    ----------
    hidden : bool
        True 表示以后启动不再弹出；False 表示每次启动都弹出。

    Returns
    -------
    bool
        保存成功返回 True，否则返回 False。
    """
    settings = load_settings()
    settings[HIDE_DISCLAIMER_KEY] = bool(hidden)
    return save_settings(settings)

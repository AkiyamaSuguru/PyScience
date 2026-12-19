# SPDX-License-Identifier: GPL-3.0-or-later
"""图形界面的本地设置文件。"""

from __future__ import annotations

from pyscience.apps.sem_figure import settings


def test_defaults_when_missing(tmp_path, monkeypatch):
    monkeypatch.setenv("PYSCIENCE_CONFIG_DIR", str(tmp_path / "none"))
    assert settings.settings_path() == tmp_path / "none" / "settings.json"
    assert settings.load_settings() == {}
    assert settings.disclaimer_hidden() is False


def test_round_trip_keeps_other_keys(tmp_path, monkeypatch):
    monkeypatch.setenv("PYSCIENCE_CONFIG_DIR", str(tmp_path))
    assert settings.save_settings({"other": 1})
    assert settings.set_disclaimer_hidden(True)
    assert settings.disclaimer_hidden() is True
    assert settings.load_settings() == {"other": 1, "hide_disclaimer": True}
    assert settings.set_disclaimer_hidden(False)
    assert settings.disclaimer_hidden() is False


def test_corrupt_file_is_ignored(tmp_path, monkeypatch):
    monkeypatch.setenv("PYSCIENCE_CONFIG_DIR", str(tmp_path))
    settings.settings_path().write_text("{not json", encoding="utf-8")
    assert settings.load_settings() == {}
    settings.settings_path().write_text("[1, 2]", encoding="utf-8")
    assert settings.disclaimer_hidden() is False


def test_unwritable_location_returns_false(tmp_path, monkeypatch):
    blocker = tmp_path / "file"
    blocker.write_text("x", encoding="utf-8")
    monkeypatch.setenv("PYSCIENCE_CONFIG_DIR", str(blocker / "sub"))
    assert settings.set_disclaimer_hidden(True) is False

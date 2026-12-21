"""A deployment changes the files while Python keeps running: no old module may survive."""

from __future__ import annotations

import os
import sys
import types

import pytest
from src.dashboard import reload


@pytest.fixture
def loaded(monkeypatch, tmp_path):
    """A fake dashboard folder, and a fake module of the old version already imported."""
    file = tmp_path / "client.py"
    file.write_text("x = 1")
    monkeypatch.setattr(reload, "_seen", {})
    monkeypatch.setattr(sys, "modules", dict(sys.modules))
    old = types.ModuleType("src.dashboard.fake_old")
    sys.modules["src.dashboard.fake_old"] = old
    # Work on a copy of the package, so that the other tests keep their modules.
    package = types.ModuleType("src.dashboard")
    package.fake_old = old
    sys.modules["src.dashboard"] = package
    return tmp_path, file


def test_modules_are_kept_while_the_files_do_not_change(loaded) -> None:
    folder, _ = loaded
    assert reload.drop_stale_modules(folder) is False  # first visit: only remembers the files
    assert reload.drop_stale_modules(folder) is False
    assert "src.dashboard.fake_old" in sys.modules


def test_modules_are_dropped_once_after_a_deployment(loaded) -> None:
    folder, file = loaded
    reload.drop_stale_modules(folder)
    os.utime(file, (1, 1))
    assert reload.drop_stale_modules(folder) is True
    assert "src.dashboard.fake_old" not in sys.modules
    assert not hasattr(sys.modules["src.dashboard"], "fake_old")
    assert "src.dashboard.reload" in sys.modules
    assert reload.drop_stale_modules(folder) is False

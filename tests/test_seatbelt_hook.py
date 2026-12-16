"""The optional Seatbelt hook: off by default, wraps the sink when on, and
falls back to the plain sink when the package is missing."""

from __future__ import annotations

import sys
import types

from freefall import seatbelt_hook
from freefall.act.executor import Executor
from freefall.act.quartz import DryRunBackend
from freefall.clock import SessionClock


def _executor():
    return Executor(DryRunBackend(), SessionClock())


def test_off_by_default(monkeypatch):
    monkeypatch.delenv("FREEFALL_SEATBELT", raising=False)
    ex = _executor()
    assert seatbelt_hook.maybe_wrap(ex) is ex


def test_missing_package_falls_back(monkeypatch, capsys):
    monkeypatch.setenv("FREEFALL_SEATBELT", "1")
    monkeypatch.setitem(sys.modules, "seatbelt", None)  # import fails
    monkeypatch.setitem(sys.modules, "seatbelt.adapters.freefall", None)
    ex = _executor()
    assert seatbelt_hook.maybe_wrap(ex) is ex
    assert "not loaded" in capsys.readouterr().err


def test_wraps_when_enabled(monkeypatch):
    monkeypatch.setenv("FREEFALL_SEATBELT", "1")

    class Wrapper:
        def __init__(self, inner):
            self.inner = inner

    mod = types.ModuleType("seatbelt.adapters.freefall")
    mod.wrap = Wrapper
    monkeypatch.setitem(sys.modules, "seatbelt", types.ModuleType("seatbelt"))
    monkeypatch.setitem(sys.modules, "seatbelt.adapters", types.ModuleType("seatbelt.adapters"))
    monkeypatch.setitem(sys.modules, "seatbelt.adapters.freefall", mod)
    ex = _executor()
    w = seatbelt_hook.maybe_wrap(ex)
    assert isinstance(w, Wrapper) and w.inner is ex
    assert seatbelt_hook.unwrap(w) is ex
    assert seatbelt_hook.unwrap(ex) is ex

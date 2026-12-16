"""Optional hook for the Seatbelt safety layer (a separate package).

Off unless FREEFALL_SEATBELT=1 and the `seatbelt` package is importable.
When on, every line the brain sends goes through Seatbelt, which asks
before actions that can't be undone, copies files before they change, and
checks after each click, keypress and typing step that it really worked: a
failed check becomes the line's error, so the brain replans instead of
reporting "ok". Nothing here changes Freefall's own safety gate, kill switch
or dry-run default.
"""

from __future__ import annotations

import os
import sys


def enabled() -> bool:
    return os.environ.get("FREEFALL_SEATBELT", "") == "1"


def maybe_wrap(sink):
    """Return `sink` wrapped by Seatbelt when enabled, else `sink` itself."""
    if not enabled():
        return sink
    try:
        from seatbelt.adapters.freefall import wrap
    except Exception as exc:  # missing package: run without it, say so once
        print(f"seatbelt: not loaded ({exc}); running without it", file=sys.stderr)
        return sink
    return wrap(sink)


def unwrap(sink):
    """The sink underneath a Seatbelt wrapper, for isinstance checks."""
    return getattr(sink, "inner", sink)

from __future__ import annotations

import sys
from datetime import datetime


def _safe_console_text(text: str) -> str:
    encoding = getattr(sys.stdout, "encoding", None) or "utf-8"
    try:
        text.encode(encoding)
        return text
    except UnicodeEncodeError:
        # Fall back to a lossy-but-safe representation instead of crashing
        # the scheduled task when the Windows console code page cannot encode
        # a character from the message.
        return text.encode(encoding, errors="backslashreplace").decode(encoding, errors="replace")


def log(message: str) -> None:
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(_safe_console_text(f"[{now}] {message}"))

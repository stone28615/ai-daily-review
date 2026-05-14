from datetime import datetime

from daily_review_app.activitywatch import ActivityWatchClient
from daily_review_app.config import load_config


def test_normalize_events_filters_lockapp() -> None:
    config = load_config()
    client = ActivityWatchClient(config)
    start_dt = datetime.fromisoformat("2026-04-28T00:00:00+08:00")
    end_dt = datetime.fromisoformat("2026-04-29T00:00:00+08:00")
    events = [
        {
            "timestamp": "2026-04-28T01:00:00+08:00",
            "duration": 120,
            "data": {"app": "LockApp.exe", "title": "Windows 默认锁屏界面"},
        },
        {
            "timestamp": "2026-04-28T10:00:00+08:00",
            "duration": 120,
            "data": {"app": "Code.exe", "title": "main.py - Visual Studio Code"},
        },
    ]

    normalized = client._normalize_events(events, start_dt, end_dt)

    assert len(normalized) == 1
    assert normalized[0].app == "Code.exe"

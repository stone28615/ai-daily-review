from datetime import date, datetime

from daily_review_app.config import load_config
from daily_review_app.event_processing import (
    build_active_sessions,
    describe_active_sessions,
    split_events_by_segments,
    sum_duration,
)
from daily_review_app.models import WindowEvent


def make_event(start: str, end: str, app: str = "Code.exe", title: str = "main.py") -> WindowEvent:
    start_dt = datetime.fromisoformat(start)
    end_dt = datetime.fromisoformat(end)
    return WindowEvent(
        app=app,
        title=title,
        start=start_dt,
        end=end_dt,
        duration_seconds=(end_dt - start_dt).total_seconds(),
    )


def test_split_events_by_segments_splits_cross_boundary_event() -> None:
    config = load_config()
    events = [
        make_event("2026-04-28T11:50:00+08:00", "2026-04-28T12:10:00+08:00"),
    ]

    result = split_events_by_segments(events, date(2026, 4, 28), config)

    assert round(sum_duration(result["上午"])) == 600
    assert round(sum_duration(result["下午"])) == 600
    assert result["晚上"] == []


def test_build_active_sessions_splits_on_large_gap() -> None:
    events = [
        make_event("2026-04-28T10:00:00+08:00", "2026-04-28T10:20:00+08:00"),
        make_event("2026-04-28T10:25:00+08:00", "2026-04-28T10:40:00+08:00"),
        make_event("2026-04-28T11:20:00+08:00", "2026-04-28T11:35:00+08:00"),
    ]

    sessions = build_active_sessions(events, gap_minutes=30)

    assert len(sessions) == 2
    assert sessions[0][0] == datetime.fromisoformat("2026-04-28T10:00:00+08:00")
    assert sessions[0][1] == datetime.fromisoformat("2026-04-28T10:40:00+08:00")
    assert sessions[1][0] == datetime.fromisoformat("2026-04-28T11:20:00+08:00")
    assert sessions[1][1] == datetime.fromisoformat("2026-04-28T11:35:00+08:00")


def test_describe_active_sessions_returns_human_summary() -> None:
    events = [
        make_event("2026-04-28T10:00:00+08:00", "2026-04-28T10:20:00+08:00"),
        make_event("2026-04-28T11:20:00+08:00", "2026-04-28T11:35:00+08:00"),
    ]

    summary = describe_active_sessions(events, gap_minutes=30)

    assert "10:00-10:20、11:20-11:35" in summary
    assert "2 段会话" in summary

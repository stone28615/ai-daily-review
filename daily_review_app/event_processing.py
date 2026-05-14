from __future__ import annotations

from datetime import date, datetime, time, timedelta

from .config import AppConfig
from .date_utils import fmt_hhmm, fmt_minutes, get_local_tz
from .models import AggregatedActivity, TimeSegment, WindowEvent


def build_segment_ranges(target_day: date, config: AppConfig) -> list[TimeSegment]:
    tz = get_local_tz()
    segments: list[TimeSegment] = []

    for segment in config.time_segments:
        start_dt = datetime.combine(target_day, segment.start).replace(tzinfo=tz)
        end_dt = datetime.combine(target_day, segment.end).replace(tzinfo=tz)

        if segment.name == "晚上":
            end_dt = datetime.combine(target_day + timedelta(days=1), time.min).replace(tzinfo=tz)

        segments.append(TimeSegment(name=segment.name, start=start_dt, end=end_dt))

    return segments


def overlap_seconds(start1: datetime, end1: datetime, start2: datetime, end2: datetime) -> float:
    start = max(start1, start2)
    end = min(end1, end2)
    return max(0, (end - start).total_seconds())


def split_events_by_segments(
    events: list[WindowEvent],
    target_day: date,
    config: AppConfig,
) -> dict[str, list[WindowEvent]]:
    segments = build_segment_ranges(target_day, config)
    result = {segment.name: [] for segment in segments}

    for event in events:
        for segment in segments:
            seconds = overlap_seconds(event.start, event.end, segment.start, segment.end)
            if seconds <= 0:
                continue

            clipped_start = max(event.start, segment.start)
            clipped_end = min(event.end, segment.end)

            result[segment.name].append(
                WindowEvent(
                    app=event.app,
                    title=event.title,
                    start=clipped_start,
                    end=clipped_end,
                    duration_seconds=round(seconds, 2),
                )
            )

    return result


def aggregate_events(events: list[WindowEvent], max_items: int) -> list[AggregatedActivity]:
    grouped: dict[tuple[str, str], AggregatedActivity] = {}

    for event in events:
        key = (event.app, event.title)

        if key not in grouped:
            grouped[key] = AggregatedActivity(
                app=event.app,
                title=event.title,
                count=0,
                duration_seconds=0.0,
                first_start=event.start,
                last_end=event.end,
            )

        row = grouped[key]
        row.count += 1
        row.duration_seconds += event.duration_seconds
        row.first_start = min(row.first_start, event.start)
        row.last_end = max(row.last_end, event.end)

    rows = list(grouped.values())
    rows.sort(key=lambda item: item.duration_seconds, reverse=True)
    return rows[:max_items]


def get_activity_span(events: list[WindowEvent]):
    if not events:
        return None
    starts = [event.start for event in events]
    ends = [event.end for event in events]
    return min(starts), max(ends)


def build_active_sessions(
    events: list[WindowEvent],
    gap_minutes: int,
) -> list[tuple[datetime, datetime]]:
    if not events:
        return []

    sorted_events = sorted(events, key=lambda event: event.start)
    gap = timedelta(minutes=gap_minutes)

    sessions: list[tuple[datetime, datetime]] = []
    current_start = sorted_events[0].start
    current_end = sorted_events[0].end

    for event in sorted_events[1:]:
        if event.start - current_end <= gap:
            current_end = max(current_end, event.end)
            continue

        sessions.append((current_start, current_end))
        current_start = event.start
        current_end = event.end

    sessions.append((current_start, current_end))
    return sessions


def describe_active_sessions(
    events: list[WindowEvent],
    gap_minutes: int,
) -> str:
    sessions = build_active_sessions(events, gap_minutes)
    if not sessions:
        return "无有效记录"

    parts = [f"{fmt_hhmm(start)}-{fmt_hhmm(end)}" for start, end in sessions]
    total_seconds = sum((end - start).total_seconds() for start, end in sessions)
    return f"{'、'.join(parts)}（{len(sessions)} 段会话，覆盖约 {fmt_minutes(total_seconds)}）"


def sum_duration(events: list[WindowEvent]) -> float:
    return sum(event.duration_seconds for event in events)


def format_aggregated_for_prompt(rows: list[AggregatedActivity]) -> str:
    if not rows:
        return "该时段没有有效 ActivityWatch 窗口记录。"

    lines = []
    for row in rows:
        lines.append(
            f"- {fmt_minutes(row.duration_seconds)} | {row.count}次 | "
            f"{fmt_hhmm(row.first_start)}-{fmt_hhmm(row.last_end)} | {row.app} | {row.title}"
        )
    return "\n".join(lines)

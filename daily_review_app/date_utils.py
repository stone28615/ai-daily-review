from __future__ import annotations

import sys
from datetime import date, datetime, time, timedelta


def get_local_tz():
    return datetime.now().astimezone().tzinfo


def parse_target_date(value: str | None) -> date:
    if not value:
        return datetime.now().date()

    value = value.strip().lower()

    if value in ["today", "t", "今天"]:
        return datetime.now().date()

    if value in ["yesterday", "y", "昨天"]:
        return datetime.now().date() - timedelta(days=1)

    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError("日期格式错误，请使用 YYYY-MM-DD，例如 2026-04-27") from exc


def choose_date_interactively() -> date:
    if not sys.stdin.isatty():
        return datetime.now().date()

    print("\n请选择要分析的日期：")
    print("  - 直接回车：今天")
    print("  - 输入 y：昨天")
    print("  - 输入 YYYY-MM-DD：指定日期")
    user_input = input("日期：").strip()

    if not user_input:
        return datetime.now().date()

    return parse_target_date(user_input)


def get_day_range(target_day: date) -> tuple[datetime, datetime]:
    tz = get_local_tz()
    start = datetime.combine(target_day, time.min).replace(tzinfo=tz)
    end = start + timedelta(days=1)
    return start, end


def iso(dt: datetime) -> str:
    return dt.isoformat()


def parse_aw_timestamp(ts: str) -> datetime:
    return datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone(get_local_tz())


def fmt_hhmm(dt: datetime) -> str:
    return dt.strftime("%H:%M")


def fmt_minutes(seconds: float) -> str:
    minutes = round(seconds / 60)
    if minutes < 60:
        return f"{minutes} 分钟"
    hours = minutes // 60
    remain = minutes % 60
    return f"{hours} 小时 {remain} 分钟" if remain else f"{hours} 小时"

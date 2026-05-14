from __future__ import annotations

import json
from datetime import date, timedelta

import requests

from .config import AppConfig
from .date_utils import get_day_range, iso, parse_aw_timestamp
from .logging_utils import log
from .models import WindowEvent
from .text_utils import clean_title, is_ignored_app, is_sensitive_event


class ActivityWatchClient:
    def __init__(self, config: AppConfig) -> None:
        self.config = config

    def get_buckets(self) -> dict:
        url = f"{self.config.aw_host}/api/0/buckets"
        response = requests.get(url, timeout=15)
        response.raise_for_status()
        return response.json()

    def find_window_buckets(self, buckets: dict) -> list[str]:
        result = []

        for bucket_id, bucket_info in buckets.items():
            bucket_text = json.dumps(bucket_info, ensure_ascii=False).lower()
            bucket_id_lower = bucket_id.lower()

            if "aw-watcher-window" in bucket_id_lower or "window" in bucket_id_lower:
                result.append(bucket_id)
            elif "aw-watcher-window" in bucket_text:
                result.append(bucket_id)

        return result

    def get_events_from_bucket(self, bucket_id: str, start_dt, end_dt) -> list[dict]:
        url = f"{self.config.aw_host}/api/0/buckets/{bucket_id}/events"
        params = {"start": iso(start_dt), "end": iso(end_dt)}
        response = requests.get(url, params=params, timeout=30)
        response.raise_for_status()
        return response.json()

    def fetch_window_events(self, target_day: date) -> list[WindowEvent]:
        start_dt, end_dt = get_day_range(target_day)

        log(f"读取 ActivityWatch buckets: {self.config.aw_host}")
        buckets = self.get_buckets()

        window_buckets = self.find_window_buckets(buckets)
        if not window_buckets:
            raise RuntimeError("没有找到 ActivityWatch window bucket，请确认 ActivityWatch 正在运行。")

        log(f"找到 window buckets: {window_buckets}")

        all_events: list[WindowEvent] = []

        for bucket_id in window_buckets:
            log(f"读取 bucket: {bucket_id}")
            try:
                events = self.get_events_from_bucket(bucket_id, start_dt, end_dt)
            except Exception as exc:
                log(f"读取 bucket 失败: {bucket_id}, error={exc}")
                continue

            all_events.extend(self._normalize_events(events, start_dt, end_dt))

        all_events.sort(key=lambda event: event.start)
        return all_events

    def _normalize_events(self, events: list[dict], start_dt, end_dt) -> list[WindowEvent]:
        normalized: list[WindowEvent] = []

        for event in events:
            data = event.get("data") or {}
            app = str(data.get("app", "")).strip()
            title = clean_title(str(data.get("title", "")).strip(), self.config.max_title_length)
            duration = float(event.get("duration") or 0)

            if not title or duration < self.config.min_event_seconds:
                continue

            if is_ignored_app(app, self.config):
                continue

            if is_sensitive_event(app, title, self.config):
                continue

            try:
                event_start = parse_aw_timestamp(event.get("timestamp", ""))
            except Exception:
                continue

            event_end = event_start + timedelta(seconds=duration)
            clipped_start = max(event_start, start_dt)
            clipped_end = min(event_end, end_dt)
            clipped_duration = (clipped_end - clipped_start).total_seconds()

            if clipped_duration < self.config.min_event_seconds:
                continue

            normalized.append(
                WindowEvent(
                    app=app,
                    title=title,
                    start=clipped_start,
                    end=clipped_end,
                    duration_seconds=round(clipped_duration, 2),
                )
            )

        return normalized

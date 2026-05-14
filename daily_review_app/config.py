from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import time
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class TimeSegmentConfig:
    name: str
    start: time
    end: time


@dataclass(frozen=True)
class AppConfig:
    aw_host: str
    minimax_api_key: str
    minimax_base_url: str
    minimax_model: str
    base_dir: Path
    report_dir: Path
    raw_dir: Path
    log_dir: Path
    min_event_seconds: int
    max_title_length: int
    max_activities_per_segment: int
    active_session_gap_minutes: int
    time_segments: tuple[TimeSegmentConfig, ...]
    sensitive_keywords: tuple[str, ...]
    sensitive_apps: tuple[str, ...]
    ignored_apps: tuple[str, ...]
    save_full_raw_titles: bool
    save_daily_raw_events: bool
    save_daily_segment_payloads: bool
    save_weekly_prompt_payloads: bool
    minimax_request_timeout_seconds: int
    minimax_max_retries: int


def _env_flag(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def load_config(base_dir: Path | None = None) -> AppConfig:
    resolved_base_dir = (base_dir or Path(__file__).resolve().parent.parent).resolve()
    report_dir = resolved_base_dir / "reports"
    raw_dir = resolved_base_dir / "raw"
    log_dir = resolved_base_dir / "logs"

    for folder in (report_dir / "daily", report_dir / "weekly", raw_dir, log_dir):
        folder.mkdir(parents=True, exist_ok=True)

    return AppConfig(
        aw_host=os.getenv("ACTIVITYWATCH_HOST", "http://localhost:5600").rstrip("/"),
        minimax_api_key=os.getenv("MINIMAX_API_KEY", "").strip(),
        minimax_base_url=os.getenv("MINIMAX_BASE_URL", "https://api.minimaxi.com/v1").rstrip("/"),
        minimax_model=os.getenv("MINIMAX_MODEL", "MiniMax-M2.7").strip(),
        base_dir=resolved_base_dir,
        report_dir=report_dir,
        raw_dir=raw_dir,
        log_dir=log_dir,
        min_event_seconds=10,
        max_title_length=160,
        max_activities_per_segment=120,
        active_session_gap_minutes=30,
        time_segments=(
            TimeSegmentConfig("上午", time(0, 0), time(12, 0)),
            TimeSegmentConfig("下午", time(12, 0), time(18, 0)),
            TimeSegmentConfig("晚上", time(18, 0), time(23, 59, 59)),
        ),
        sensitive_keywords=(
            "password", "passwd", "pwd", "密码", "验证码", "token", "api key", "apikey",
            "secret", "私钥", "银行卡", "身份证", "支付密码", "支付宝", "微信支付",
            "银行", "登录", "login", "authenticator", "认证器",
        ),
        sensitive_apps=(
            "1password", "bitwarden", "keepass", "authenticator",
            "microsoft authenticator", "google authenticator",
        ),
        ignored_apps=(
            "lockapp.exe",
        ),
        save_full_raw_titles=_env_flag("SAVE_FULL_RAW_TITLES", False),
        save_daily_raw_events=_env_flag("SAVE_DAILY_RAW_EVENTS", False),
        save_daily_segment_payloads=_env_flag("SAVE_DAILY_SEGMENT_PAYLOADS", False),
        save_weekly_prompt_payloads=_env_flag("SAVE_WEEKLY_PROMPT_PAYLOADS", False),
        minimax_request_timeout_seconds=int(os.getenv("MINIMAX_REQUEST_TIMEOUT_SECONDS", "240")),
        minimax_max_retries=int(os.getenv("MINIMAX_MAX_RETRIES", "2")),
    )

from datetime import date, datetime

from daily_review_app.config import load_config
from daily_review_app.models import WindowEvent
from daily_review_app.reporting import DailyReportService


class StubActivityWatchClient:
    def __init__(self, events: list[WindowEvent]) -> None:
        self._events = events

    def fetch_window_events(self, target_day: date) -> list[WindowEvent]:
        return self._events


class StubMiniMaxClient:
    def __init__(self, content: str = "# Stub Daily Report") -> None:
        self.content = content

    def generate(self, prompt: str, system_prompt: str, temperature: float = 1.0) -> str:
        return self.content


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


def test_no_ai_writes_debug_report_instead_of_daily_report(tmp_path) -> None:
    config = load_config(tmp_path)
    service = DailyReportService(
        config=config,
        aw_client=StubActivityWatchClient(
            [make_event("2026-04-28T10:00:00+08:00", "2026-04-28T10:30:00+08:00")]
        ),
        llm_client=StubMiniMaxClient(),
    )

    output_file = service.generate(date(2026, 4, 28), no_ai=True)

    daily_report_path = config.report_dir / "daily" / "2026-04-28_activity_log.md"
    debug_report_path = config.report_dir / "daily" / "2026-04-28_activity_log_debug.md"
    segment_summary_path = config.report_dir / "daily" / "2026-04-28_segment_summaries.md"
    raw_path = config.raw_dir / "aw_events_2026-04-28.json"
    payload_path = config.raw_dir / "segment_payloads_2026-04-28.json"

    assert output_file == debug_report_path
    assert debug_report_path.exists()
    assert not daily_report_path.exists()
    assert segment_summary_path.exists()
    assert raw_path.exists()
    assert payload_path.exists()
    assert "`--no-ai`" in debug_report_path.read_text(encoding="utf-8")


def test_default_run_does_not_persist_raw_or_payload_artifacts(tmp_path) -> None:
    config = load_config(tmp_path)
    service = DailyReportService(
        config=config,
        aw_client=StubActivityWatchClient(
            [make_event("2026-04-28T10:00:00+08:00", "2026-04-28T10:30:00+08:00")]
        ),
        llm_client=StubMiniMaxClient(),
    )

    output_file = service.generate(date(2026, 4, 28), no_ai=False)

    assert output_file == config.report_dir / "daily" / "2026-04-28_activity_log.md"
    assert output_file.exists()
    assert not (config.raw_dir / "aw_events_2026-04-28.json").exists()
    assert not (config.raw_dir / "segment_payloads_2026-04-28.json").exists()

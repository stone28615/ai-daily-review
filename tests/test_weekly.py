from datetime import date

from daily_review_app.config import load_config
from daily_review_app.weekly import WeeklyReportService


class StubMiniMaxClient:
    def __init__(self) -> None:
        self.responses = iter(
            [
                "# Weekly Structure",
                "# Weekly Analysis",
                "# Weekly Review",
            ]
        )

    def generate(self, prompt: str, system_prompt: str, temperature: float = 1.0) -> str:
        return next(self.responses)


def test_weekly_no_ai_writes_debug_file_under_reports_weekly(tmp_path) -> None:
    config = load_config(tmp_path)
    daily_dir = config.report_dir / "daily"
    daily_dir.mkdir(parents=True, exist_ok=True)
    (daily_dir / "2026-04-27_activity_log.md").write_text("# 2026-04-27 活动记录", encoding="utf-8")

    service = WeeklyReportService(config=config, llm_client=StubMiniMaxClient())
    output_file = service.generate(date(2026, 4, 27), date(2026, 5, 3), no_ai=True)

    assert "reports" in str(output_file)
    assert "weekly" in str(output_file)
    assert "2026-04-27_2026-05-03" in output_file.name
    assert (config.raw_dir / "2026-04-27_2026-05-03_weekly_payloads.json").exists()


def test_weekly_missing_daily_reports_does_not_crash(tmp_path) -> None:
    config = load_config(tmp_path)
    daily_dir = config.report_dir / "daily"
    daily_dir.mkdir(parents=True, exist_ok=True)
    (daily_dir / "2026-04-27_activity_log.md").write_text("# 2026-04-27 活动记录", encoding="utf-8")

    service = WeeklyReportService(config=config, llm_client=StubMiniMaxClient())
    output_file = service.generate(date(2026, 4, 27), date(2026, 4, 29), no_ai=True)
    debug_text = output_file.read_text(encoding="utf-8")

    assert output_file.exists()
    assert "2026-04-28" in debug_text
    assert "2026-04-29" in debug_text


def test_default_weekly_run_does_not_persist_prompt_payload(tmp_path) -> None:
    config = load_config(tmp_path)
    daily_dir = config.report_dir / "daily"
    daily_dir.mkdir(parents=True, exist_ok=True)
    (daily_dir / "2026-04-27_activity_log.md").write_text("# 2026-04-27 活动记录", encoding="utf-8")

    service = WeeklyReportService(config=config, llm_client=StubMiniMaxClient())
    output_file = service.generate(date(2026, 4, 27), date(2026, 4, 27), no_ai=False)

    assert output_file == config.report_dir / "weekly" / "2026-04-27_2026-04-27_weekly_review.md"
    assert output_file.exists()
    assert not (config.raw_dir / "2026-04-27_2026-04-27_weekly_payloads.json").exists()

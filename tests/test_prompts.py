from datetime import datetime

from daily_review_app.prompts import (
    build_daily_neutral_prompt,
    build_weekly_analysis_prompt,
)
from daily_review_app.models import WindowEvent


def make_event(start: str, end: str) -> WindowEvent:
    start_dt = datetime.fromisoformat(start)
    end_dt = datetime.fromisoformat(end)
    return WindowEvent(
        app="Code.exe",
        title="main.py",
        start=start_dt,
        end=end_dt,
        duration_seconds=(end_dt - start_dt).total_seconds(),
    )


def test_daily_neutral_prompt_uses_new_sections() -> None:
    prompt = build_daily_neutral_prompt(
        report_date="2026-04-28",
        all_events=[make_event("2026-04-28T10:00:00+08:00", "2026-04-28T10:20:00+08:00")],
        segment_summaries={"上午": "示例分段摘要"},
        active_session_gap_minutes=30,
    )

    assert "按时间顺序的活动回放" in prompt
    assert "主要活动分类" in prompt
    assert "时间分布" in prompt
    assert "## 4. 行为诊断" not in prompt
    assert "## 6. 明天的 3 个干预动作" not in prompt


def test_weekly_analysis_prompt_includes_behavior_observation_and_actions() -> None:
    prompt = build_weekly_analysis_prompt(
        week_start="2026-04-27",
        week_end="2026-05-03",
        weekly_structure_text="结构稿",
        daily_reports_text="日报集合",
    )

    assert "行为模式观察" in prompt
    assert "下周 3 个优化动作" in prompt

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

from .config import AppConfig
from .io_utils import read_text, save_json, write_text
from .llm import MiniMaxClient
from .logging_utils import log
from .prompts import (
    WEEKLY_ANALYSIS_SYSTEM_PROMPT,
    WEEKLY_FINAL_SYSTEM_PROMPT,
    WEEKLY_STRUCTURE_SYSTEM_PROMPT,
    build_weekly_analysis_prompt,
    build_weekly_final_prompt,
    build_weekly_structure_prompt,
)


@dataclass(frozen=True)
class WeeklyArtifacts:
    structure_file: Path
    analysis_file: Path
    review_file: Path
    debug_file: Path
    payload_file: Path


class WeeklyReportService:
    def __init__(self, config: AppConfig, llm_client: MiniMaxClient) -> None:
        self.config = config
        self.llm_client = llm_client

    def generate(self, week_start: date, week_end: date, no_ai: bool = False) -> Path:
        if week_end < week_start:
            raise ValueError("周报结束日期不能早于开始日期。")

        start_text = week_start.isoformat()
        end_text = week_end.isoformat()
        artifacts = self._build_artifact_paths(start_text, end_text)

        daily_reports, missing_dates = self._load_daily_reports(week_start, week_end)
        bundle_text = self._build_daily_report_bundle(daily_reports, missing_dates)

        if not daily_reports:
            content = self._generate_empty_weekly_review(start_text, end_text, missing_dates)
            output_file = artifacts.debug_file if no_ai else artifacts.review_file
            write_text(output_file, content)
            return output_file

        structure_prompt = build_weekly_structure_prompt(start_text, end_text, bundle_text)
        payload: dict[str, object] = {
            "week_start": start_text,
            "week_end": end_text,
            "included_dates": list(daily_reports.keys()),
            "missing_dates": missing_dates,
            "daily_reports_text": bundle_text,
            "structure_prompt": structure_prompt,
        }

        if no_ai:
            payload["analysis_prompt"] = build_weekly_analysis_prompt(
                start_text,
                end_text,
                "[[WEEKLY_STRUCTURE_OUTPUT]]",
                bundle_text,
            )
            payload["final_prompt"] = build_weekly_final_prompt(
                start_text,
                end_text,
                "[[WEEKLY_STRUCTURE_OUTPUT]]",
                "[[WEEKLY_ANALYSIS_OUTPUT]]",
            )
            if self._should_save_prompt_payloads(no_ai):
                save_json(artifacts.payload_file, payload)
            write_text(artifacts.debug_file, self._build_debug_markdown(start_text, end_text, artifacts, missing_dates))
            return artifacts.debug_file

        log(f"调用 MiniMax 生成周报结构稿: {start_text} - {end_text}")
        structure_text = self.llm_client.generate(
            prompt=structure_prompt,
            system_prompt=WEEKLY_STRUCTURE_SYSTEM_PROMPT,
            temperature=0.3,
        )
        write_text(artifacts.structure_file, structure_text)

        analysis_prompt = build_weekly_analysis_prompt(start_text, end_text, structure_text, bundle_text)
        payload["analysis_prompt"] = analysis_prompt

        log(f"调用 MiniMax 生成周度行为观察: {start_text} - {end_text}")
        analysis_text = self.llm_client.generate(
            prompt=analysis_prompt,
            system_prompt=WEEKLY_ANALYSIS_SYSTEM_PROMPT,
            temperature=0.35,
        )
        write_text(artifacts.analysis_file, analysis_text)

        final_prompt = build_weekly_final_prompt(start_text, end_text, structure_text, analysis_text)
        payload["final_prompt"] = final_prompt
        if self._should_save_prompt_payloads(no_ai):
            save_json(artifacts.payload_file, payload)

        log(f"调用 MiniMax 生成最终周报: {start_text} - {end_text}")
        final_text = self.llm_client.generate(
            prompt=final_prompt,
            system_prompt=WEEKLY_FINAL_SYSTEM_PROMPT,
            temperature=0.35,
        )
        write_text(artifacts.review_file, final_text)
        return artifacts.review_file

    def _build_artifact_paths(self, start_text: str, end_text: str) -> WeeklyArtifacts:
        weekly_dir = self.config.report_dir / "weekly"
        prefix = f"{start_text}_{end_text}"
        return WeeklyArtifacts(
            structure_file=weekly_dir / f"{prefix}_weekly_structure.md",
            analysis_file=weekly_dir / f"{prefix}_weekly_analysis.md",
            review_file=weekly_dir / f"{prefix}_weekly_review.md",
            debug_file=weekly_dir / f"{prefix}_weekly_debug.md",
            payload_file=self.config.raw_dir / f"{prefix}_weekly_payloads.json",
        )

    def _load_daily_reports(self, week_start: date, week_end: date) -> tuple[dict[str, str], list[str]]:
        reports: dict[str, str] = {}
        missing_dates: list[str] = []

        current = week_start
        while current <= week_end:
            current_text = current.isoformat()
            report_path = self._find_daily_report_path(current_text)
            if report_path is None:
                missing_dates.append(current_text)
                log(f"周报缺少日报: {current_text}")
            else:
                reports[current_text] = read_text(report_path)
            current += timedelta(days=1)

        return reports, missing_dates

    def _find_daily_report_path(self, report_date: str) -> Path | None:
        candidates = [
            self.config.report_dir / "daily" / f"{report_date}_activity_log.md",
            self.config.report_dir / f"daily_report_{report_date}.md",
        ]
        for candidate in candidates:
            if candidate.exists():
                return candidate
        return None

    def _build_daily_report_bundle(self, daily_reports: dict[str, str], missing_dates: list[str]) -> str:
        sections = [f"# {report_date}\n\n{content}" for report_date, content in daily_reports.items()]
        if missing_dates:
            sections.append(
                "## 缺失日报日期\n\n"
                + "\n".join(f"- {report_date}" for report_date in missing_dates)
            )
        return "\n\n---\n\n".join(sections)

    def _build_debug_markdown(
        self,
        start_text: str,
        end_text: str,
        artifacts: WeeklyArtifacts,
        missing_dates: list[str],
    ) -> str:
        missing_text = "\n".join(f"- {value}" for value in missing_dates) if missing_dates else "- 无"
        payload_line = (
            f"- Prompt payload：`{artifacts.payload_file}`"
            if self._should_save_prompt_payloads(True)
            else "- Prompt payload：未落盘（默认仅在调试或显式开启时保存）"
        )
        return f"""# {start_text} 至 {end_text} Weekly Debug

> 当前运行使用 `--no-ai`，未调用 MiniMax，未生成正式周复盘。

## 调试产物

{payload_line}
- 调试说明：`{artifacts.debug_file}`

## 缺失日报

{missing_text}
"""

    def _generate_empty_weekly_review(self, start_text: str, end_text: str, missing_dates: list[str]) -> str:
        missing_text = "\n".join(f"- {value}" for value in missing_dates) if missing_dates else "- 未发现"
        return f"""# {start_text} 至 {end_text} 周复盘

---

## 1. 本周概览

本周没有读取到可用日报，暂时无法生成周度复盘。

---

## 2. 本周主线

- 未从日报中明确识别。

---

## 3. 关键进展

- 未从日报中明确识别。

---

## 4. 时间投入结构

- 缺少足够日报数据，无法汇总。

---

## 5. 重要上下文

- 未从日报中明确识别。

---

## 6. 行为模式观察

- 缺少足够日报数据，未生成观察。

---

## 7. 本周最大摩擦点

- 缺少足够日报数据，未生成判断。

---

## 8. 下周 3 个优化动作

- 缺少足够日报数据，未生成建议。

---

## 9. 适合保留的做法

- 缺少足够日报数据，未生成总结。

---

## 10. 数据可信度

- 本周没有读取到可用日报。
- 缺失日期：
{missing_text}
"""

    def _should_save_prompt_payloads(self, no_ai: bool) -> bool:
        return no_ai or self.config.save_weekly_prompt_payloads

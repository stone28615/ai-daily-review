from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from pathlib import Path

from .activitywatch import ActivityWatchClient
from .config import AppConfig
from .event_processing import (
    aggregate_events,
    build_segment_ranges,
    format_aggregated_for_prompt,
    split_events_by_segments,
    sum_duration,
)
from .io_utils import save_json, write_text
from .llm import MiniMaxClient
from .logging_utils import log
from .prompts import (
    DAILY_NEUTRAL_SYSTEM_PROMPT,
    SEGMENT_SYSTEM_PROMPT,
    build_daily_neutral_prompt,
    build_segment_prompt,
)
from .text_utils import redact_window_title


@dataclass(frozen=True)
class ReportArtifacts:
    report_file: Path
    debug_file: Path
    raw_path: Path
    payload_path: Path
    segment_summary_path: Path


class DailyReportService:
    def __init__(
        self,
        config: AppConfig,
        aw_client: ActivityWatchClient,
        llm_client: MiniMaxClient,
    ) -> None:
        self.config = config
        self.aw_client = aw_client
        self.llm_client = llm_client

    def generate(self, target_day: date, no_ai: bool = False) -> Path:
        report_date = target_day.isoformat()
        log(f"开始生成日报: {report_date}")

        events = self.aw_client.fetch_window_events(target_day)
        log(f"获取到有效窗口事件: {len(events)} 条")

        artifacts = self._build_artifact_paths(report_date)
        self._save_raw_events_if_enabled(artifacts, events, no_ai)

        output_file = artifacts.debug_file if no_ai else artifacts.report_file
        if not events:
            content = self.generate_empty_debug_report(report_date) if no_ai else self.generate_empty_report(report_date)
            write_text(output_file, content)
            log(f"输出已保存: {output_file}")
            return output_file

        final_report = self._build_report_content(
            target_day=target_day,
            report_date=report_date,
            events=events,
            no_ai=no_ai,
            artifacts=artifacts,
        )

        write_text(output_file, final_report)
        log(f"最终输出已保存: {output_file}")
        return output_file

    def _build_artifact_paths(self, report_date: str) -> ReportArtifacts:
        daily_dir = self.config.report_dir / "daily"
        return ReportArtifacts(
            report_file=daily_dir / f"{report_date}_activity_log.md",
            debug_file=daily_dir / f"{report_date}_activity_log_debug.md",
            raw_path=self.config.raw_dir / f"aw_events_{report_date}.json",
            payload_path=self.config.raw_dir / f"segment_payloads_{report_date}.json",
            segment_summary_path=daily_dir / f"{report_date}_segment_summaries.md",
        )

    def _serialize_event(self, event) -> dict:
        payload = event.to_dict()
        if not self.config.save_full_raw_titles:
            payload["title"] = redact_window_title(event.title, self.config.sensitive_keywords)
        return payload

    def _serialize_aggregated_row(self, row) -> dict:
        payload = row.to_dict()
        if not self.config.save_full_raw_titles:
            payload["title"] = redact_window_title(row.title, self.config.sensitive_keywords)
        return payload

    def _build_report_content(
        self,
        target_day: date,
        report_date: str,
        events,
        no_ai: bool,
        artifacts: ReportArtifacts,
    ) -> str:
        segmented = split_events_by_segments(events, target_day, self.config)
        segment_ranges = {segment.name: segment for segment in build_segment_ranges(target_day, self.config)}

        segment_payloads: dict[str, dict] = {}
        segment_summaries: dict[str, str] = {}

        for segment_name, segment_events in segmented.items():
            segment = segment_ranges[segment_name]
            aggregated = aggregate_events(segment_events, self.config.max_activities_per_segment)
            aggregated_text = format_aggregated_for_prompt(aggregated)

            segment_payloads[segment_name] = {
                "event_count": len(segment_events),
                "active_duration_seconds": round(sum_duration(segment_events), 2),
                "aggregated": [self._serialize_aggregated_row(row) for row in aggregated],
            }

            if not segment_events:
                segment_summaries[segment_name] = f"""## {segment_name}活动归纳

该时间段没有有效 ActivityWatch 窗口记录。
"""
                continue

            if no_ai:
                segment_summaries[segment_name] = f"""## {segment_name}活动归纳

### 聚合记录

{aggregated_text}
"""
                continue

            log(f"调用 MiniMax 归纳 {segment_name}，事件数: {len(segment_events)}")
            segment_prompt = build_segment_prompt(
                report_date=report_date,
                segment_name=segment_name,
                segment_start=segment.start,
                segment_end=segment.end,
                segment_events=segment_events,
                aggregated_text=aggregated_text,
            )
            segment_summaries[segment_name] = self.llm_client.generate(
                prompt=segment_prompt,
                system_prompt=SEGMENT_SYSTEM_PROMPT,
                temperature=0.3,
            )

        if self._should_save_segment_payloads(no_ai):
            save_json(artifacts.payload_path, segment_payloads)
            log(f"分段聚合数据已保存: {artifacts.payload_path}")

        segment_summary_text = "".join(
            f"\n\n---\n\n# {name}\n\n{summary}\n"
            for name, summary in segment_summaries.items()
        )
        write_text(artifacts.segment_summary_path, segment_summary_text)
        log(f"分段归纳已保存: {artifacts.segment_summary_path}")

        if no_ai:
            raw_line = (
                f"- 原始事件：`{artifacts.raw_path}`"
                if self._should_save_raw_events(no_ai)
                else "- 原始事件：未落盘（默认仅在调试或显式开启时保存）"
            )
            payload_line = (
                f"- 分段 payload：`{artifacts.payload_path}`"
                if self._should_save_segment_payloads(no_ai)
                else "- 分段 payload：未落盘（默认仅在调试或显式开启时保存）"
            )
            return f"""# {report_date} Daily Debug

> 当前运行使用 `--no-ai`，未调用 MiniMax，未生成正式活动记录。

## 调试产物

{raw_line}
{payload_line}
- 分段归纳：`{artifacts.segment_summary_path}`
"""

        log("调用 MiniMax 生成中性日报")
        daily_prompt = build_daily_neutral_prompt(
            report_date=report_date,
            all_events=events,
            segment_summaries=segment_summaries,
            active_session_gap_minutes=self.config.active_session_gap_minutes,
        )
        return self.llm_client.generate(
            prompt=daily_prompt,
            system_prompt=DAILY_NEUTRAL_SYSTEM_PROMPT,
            temperature=0.35,
        )

    @staticmethod
    def generate_empty_report(report_date: str) -> str:
        return f"""# {report_date} 活动记录

> **分析时段**：无有效记录  
> **数据来源**：ActivityWatch 窗口活动记录

---

## 1. 按时间顺序的活动回放

今日没有获取到有效窗口活动记录。

---

## 2. 主要活动分类

- 未识别到可归纳活动。

---

## 3. 时间分布

| 活动类型 | 估算时间 | 依据 |
|---|---:|---|
| 未识别活动 | 0 分钟 | 无有效窗口记录 |

---

## 4. 当前上下文

- 未从窗口记录中明确识别。

---

## 5. 可见产物

未从窗口记录中明确识别。

---

## 6. 备注与不确定性

- 本日报基于 ActivityWatch 的应用名、窗口标题和持续时长生成。
- 今日没有获取到有效数据，可能是 ActivityWatch 未运行、设备未使用，或查询日期不正确。
"""

    @staticmethod
    def generate_empty_debug_report(report_date: str) -> str:
        return f"""# {report_date} Daily Debug

> `--no-ai` 模式未获取到有效事件，未生成正式活动记录。
"""

    def _should_save_raw_events(self, no_ai: bool) -> bool:
        return no_ai or self.config.save_daily_raw_events

    def _should_save_segment_payloads(self, no_ai: bool) -> bool:
        return no_ai or self.config.save_daily_segment_payloads

    def _save_raw_events_if_enabled(self, artifacts: ReportArtifacts, events, no_ai: bool) -> None:
        if not self._should_save_raw_events(no_ai):
            return

        save_json(artifacts.raw_path, [self._serialize_event(event) for event in events])
        log(f"原始事件已保存: {artifacts.raw_path}")

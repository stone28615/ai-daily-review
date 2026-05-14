from __future__ import annotations

from .daily_prompts import (
    DAILY_NEUTRAL_SYSTEM_PROMPT,
    FINAL_SYSTEM_PROMPT,
    LEGACY_DAILY_REVIEW_SYSTEM_PROMPT,
    SEGMENT_SYSTEM_PROMPT,
    build_daily_neutral_prompt,
    build_final_prompt,
    build_segment_prompt,
)
from .weekly_prompts import (
    WEEKLY_ANALYSIS_SYSTEM_PROMPT,
    WEEKLY_FINAL_SYSTEM_PROMPT,
    WEEKLY_STRUCTURE_SYSTEM_PROMPT,
    build_weekly_analysis_prompt,
    build_weekly_final_prompt,
    build_weekly_structure_prompt,
)

__all__ = [
    "DAILY_NEUTRAL_SYSTEM_PROMPT",
    "FINAL_SYSTEM_PROMPT",
    "LEGACY_DAILY_REVIEW_SYSTEM_PROMPT",
    "SEGMENT_SYSTEM_PROMPT",
    "WEEKLY_ANALYSIS_SYSTEM_PROMPT",
    "WEEKLY_FINAL_SYSTEM_PROMPT",
    "WEEKLY_STRUCTURE_SYSTEM_PROMPT",
    "build_daily_neutral_prompt",
    "build_final_prompt",
    "build_segment_prompt",
    "build_weekly_analysis_prompt",
    "build_weekly_final_prompt",
    "build_weekly_structure_prompt",
]

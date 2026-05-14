# AI Daily Review

[![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)](#requirements)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![ActivityWatch](https://img.shields.io/badge/data-ActivityWatch-orange.svg)](https://activitywatch.net/)
[![MiniMax](https://img.shields.io/badge/llm-MiniMax-black.svg)](#configuration)

`ai-daily-review` is a local CLI tool that reads desktop window activity from ActivityWatch, generates factual daily Markdown logs, and then builds weekly reviews from those daily logs.

Chinese documentation: [README.zh-CN.md](README.zh-CN.md).

## Overview

- [Features](#features)
- [Screenshots](#screenshots)
- [Workflow](#workflow)
- [Requirements](#requirements)
- [Install](#install)
- [Configuration](#configuration)
- [Usage](#usage)
- [Privacy Notes](#privacy-notes)
- [Windows Automation](#windows-automation)

This release copy has been sanitized for open-source publication:
- No `.env`, `raw/`, `reports/`, `logs/`, `.git/`, or test cache artifacts.
- No personal activity samples, historical reports, API keys, or machine-specific paths.
- Privacy-sensitive raw titles are not persisted by default.

## Features

- Daily review: timeline-oriented summaries focused on observable facts.
- Weekly review: aggregates existing daily logs into a weekly structure, behavior observations, and final recap.
- Privacy controls: sensitive apps and keywords can be filtered.
- Windows automation: includes scheduled-task helper scripts.

## Screenshots

Replace these placeholder images with real screenshots before publishing broadly.

### Daily Log Example

![Daily log screenshot placeholder](docs/screenshots/daily-log-placeholder.png)

### Weekly Review Example

![Weekly review screenshot placeholder](docs/screenshots/weekly-review-placeholder.png)

## Workflow

1. Read `window bucket` events from the ActivityWatch API.
2. Filter short events, ignored apps, and sensitive titles.
3. Aggregate activity by time segment.
4. Call MiniMax to generate segment summaries, daily logs, and weekly reviews.

## Requirements

- Python 3.9+
- [ActivityWatch](https://activitywatch.net/) installed and running
- A MiniMax API key

## Install

```bash
git clone https://github.com/stone28615/ai-daily-review.git
cd ai-daily-review
pip install -r requirements.txt
```

For tests:

```bash
pip install pytest
pytest
```

## Configuration

Copy `.env.example` to `.env` and fill in your own values:

```env
MINIMAX_API_KEY=your_api_key
MINIMAX_BASE_URL=https://api.minimaxi.com/v1
MINIMAX_MODEL=MiniMax-M2.7
ACTIVITYWATCH_HOST=http://localhost:5600
```

Optional settings:

- `SAVE_FULL_RAW_TITLES=false`
- `SAVE_DAILY_RAW_EVENTS=false`
- `SAVE_DAILY_SEGMENT_PAYLOADS=false`
- `SAVE_WEEKLY_PROMPT_PAYLOADS=false`
- `MINIMAX_REQUEST_TIMEOUT_SECONDS=240`
- `MINIMAX_MAX_RETRIES=2`

## Usage

Generate today's daily log:

```bash
python daily_review.py
```

Generate a daily log for a specific date:

```bash
python daily_review.py --date 2026-04-28
```

Generate debug artifacts without calling the model:

```bash
python daily_review.py --date 2026-04-28 --no-ai
```

Generate a weekly review:

```bash
python daily_review.py weekly --start 2026-04-27 --end 2026-05-03
```

Generate weekly debug artifacts:

```bash
python daily_review.py weekly --start 2026-04-27 --end 2026-05-03 --no-ai
```

## Output Directories

- `reports/daily/`
- `reports/weekly/`
- `raw/`
- `logs/`

These directories are ignored by Git by default.

## Privacy Notes

- This repository does not bundle any real user activity data.
- Do not commit `.env`, generated reports, or raw event dumps.
- Review the sensitive keyword and sensitive app lists before using the tool with personal data.

## Windows Automation

Included scripts:

- `run_daily_review.bat`
- `run_weekly_review.ps1`
- `create_task.ps1`
- `remove_task.ps1`
- `create_weekly_task.ps1`
- `remove_weekly_task.ps1`

Python resolution order:

1. `AI_DAILY_REVIEW_PYTHON`
2. `.venv\Scripts\python.exe`
3. system `python`

## Project Layout

```text
daily_review.py
daily_review_app/
tests/
```

## Limitations

- Output quality depends on window title quality and model stability.
- The tool only sees window activity, not offline work or true task quality.
- Weekly reviews depend on existing daily logs.

## License

MIT

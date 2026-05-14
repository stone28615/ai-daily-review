# AI Daily Review

`ai-daily-review` 是一个本地 CLI 工具：从 ActivityWatch 读取桌面窗口活动数据，生成偏事实记录的 Markdown 日报，并在此基础上汇总生成周报。

这份发布副本已经做过开源前清理：
- 不包含 `.env`、`raw/`、`reports/`、`logs/`、`.git/` 和测试缓存。
- 不包含真实个人活动样本、历史日报周报、API 密钥和本机绝对路径。
- 默认不落盘完整原始窗口标题，隐私策略更保守。

英文说明见 [README.md](README.md)。

## 导航

- [功能](#功能)
- [截图](#截图)
- [工作流](#工作流)
- [环境要求](#环境要求)
- [安装](#安装)
- [配置](#配置)
- [用法](#用法)
- [隐私说明](#隐私说明)
- [Windows 自动任务](#windows-自动任务)

## 功能

- 日报：按时间顺序归纳窗口活动，突出事实、时长、上下文和可见产物。
- 周报：基于已有日报做周维度压缩、行为观察和最终周复盘。
- 脱敏：支持敏感应用和敏感关键词过滤。
- 自动化：内置 Windows 计划任务辅助脚本。

## 截图

正式发布前请把下列占位图替换为真实脱敏截图。

### 日报示例

![日报截图占位](docs/screenshots/daily-log-placeholder.png)

### 周报示例

![周报截图占位](docs/screenshots/weekly-review-placeholder.png)

## 工作流

1. 从 ActivityWatch API 读取 `window bucket` 事件。
2. 过滤短事件、忽略应用和敏感窗口标题。
3. 按时间段聚合活动。
4. 调用 MiniMax 生成分段归纳、日报和周报。

## 环境要求

- Python 3.9+
- [ActivityWatch](https://activitywatch.net/) 已安装并运行
- MiniMax API Key

## 安装

```bash
git clone https://github.com/stone28615/ai-daily-review.git
cd ai-daily-review
pip install -r requirements.txt
```

如果要运行测试：

```bash
pip install pytest
pytest
```

## 配置

复制 `.env.example` 为 `.env`，再填写自己的配置：

```env
MINIMAX_API_KEY=your_api_key
MINIMAX_BASE_URL=https://api.minimaxi.com/v1
MINIMAX_MODEL=MiniMax-M2.7
ACTIVITYWATCH_HOST=http://localhost:5600
```

可选项：

- `SAVE_FULL_RAW_TITLES=false`
- `SAVE_DAILY_RAW_EVENTS=false`
- `SAVE_DAILY_SEGMENT_PAYLOADS=false`
- `SAVE_WEEKLY_PROMPT_PAYLOADS=false`
- `MINIMAX_REQUEST_TIMEOUT_SECONDS=240`
- `MINIMAX_MAX_RETRIES=2`

## 用法

生成今天的日报：

```bash
python daily_review.py
```

生成指定日期日报：

```bash
python daily_review.py --date 2026-04-28
```

生成调试产物但不调用模型：

```bash
python daily_review.py --date 2026-04-28 --no-ai
```

生成周报：

```bash
python daily_review.py weekly --start 2026-04-27 --end 2026-05-03
```

生成周报调试产物：

```bash
python daily_review.py weekly --start 2026-04-27 --end 2026-05-03 --no-ai
```

## 输出目录

- `reports/daily/`
- `reports/weekly/`
- `raw/`
- `logs/`

这些目录默认都被 Git 忽略。

## 隐私说明

- 仓库不附带任何真实用户活动数据。
- 不要提交 `.env`、生成的日报周报和原始事件 dump。
- 在处理个人数据前，建议先检查敏感关键词和敏感应用列表是否符合你的使用场景。

## Windows 自动任务

仓库自带以下脚本：

- `run_daily_review.bat`
- `run_weekly_review.ps1`
- `create_task.ps1`
- `remove_task.ps1`
- `create_weekly_task.ps1`
- `remove_weekly_task.ps1`

Python 解析顺序：

1. 环境变量 `AI_DAILY_REVIEW_PYTHON`
2. `.venv\Scripts\python.exe`
3. 系统 `python`

## 项目结构

```text
daily_review.py
daily_review_app/
tests/
```

## 已知限制

- 输出质量依赖窗口标题质量和模型稳定性。
- 工具只能观察到窗口活动，无法完整判断离线工作、思考过程或真实任务质量。
- 周报依赖已有日报，日报缺失会影响周报完整性。

## License

MIT

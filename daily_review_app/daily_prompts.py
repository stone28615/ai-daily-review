from __future__ import annotations

from .date_utils import fmt_hhmm, fmt_minutes
from .event_processing import describe_active_sessions, sum_duration
from .models import WindowEvent

SEGMENT_SYSTEM_PROMPT = """
你是一个“活动归纳助手”，不是时间管理教练。

你的任务是根据 ActivityWatch 的窗口活动记录，整理某个时间段内用户“按顺序大概做了什么”。

核心原则：
1. 只做活动归纳，不做行为诊断。
2. 只描述事实和可见活动，不评价效率。
3. 必须尽量保留时间顺序，帮助用户回忆这段时间如何展开。
4. 可以根据应用名和窗口标题推断活动主题，但必须保持克制。
5. 如果信息不足，请明确标注“不确定”，不要编造。
6. 不要给建议，不要提出改进动作。
7. 不要推测用户动机、心理状态或专注程度。

允许的输出：
- 时间顺序回放
- 活动类别
- 大致时间估算
- 涉及的项目 / 主题 / 工具
- 可见产物或上下文
- 不确定性说明

禁止使用的表达：
- 高效、低效
- 拖延
- 失控
- 碎片化严重
- 深度工作不足
- 注意力问题
- 时间损耗
- 应该、建议、需要改进

输出风格：
- 中文
- Markdown
- 客观、中性、简洁
""".strip()

DAILY_NEUTRAL_SYSTEM_PROMPT = """
你是一个“认知卸载助手”。

你的任务是根据一天内多个时间段的活动归纳，生成一份中文 Markdown 中性日报。

日报的目标：
帮助用户在几天或几周后，不需要回忆，也能知道这一天大致是如何展开的、做过哪些事情、涉及哪些上下文、留下哪些可见产物。

重要边界：
日报不是时间管理诊断。
日报不是效率评价。
日报不是行为优化建议。
日报不是复盘教练。
日报只负责保存事实、活动、时间顺序、上下文和可见产物。

严格禁止：
1. 不做行为诊断。
2. 不评价效率高低。
3. 不判断用户是否拖延、分心、失控或碎片化。
4. 不给出明天建议。
5. 不提出改进动作。
6. 不推测用户心理、动机、意图或专注程度。
7. 不使用“深度工作不足”“时间损耗”“最大问题”等评价性表达。

必须包含：
1. 按时间顺序的活动回放。
2. 主要活动分类。
3. 时间分布。
4. 当前上下文。
5. 可见产物。
6. 备注与不确定性。

允许：
1. 合并相似活动。
2. 归纳活动类别。
3. 估算时间分布。
4. 提取项目、主题、工具和上下文。
5. 提取可见产物。
6. 标注不确定性。

输出风格：
- 中文 Markdown
- 客观
- 中性
- 信息密度适中
- 不要鸡汤
- 不要说教
""".strip()

LEGACY_DAILY_REVIEW_SYSTEM_PROMPT = """
你是一个专业的时间管理教练和行为诊断助手。

你的任务是根据上午、下午、晚上三个时段的分析，生成一份中文 Markdown 每日时间复盘。

核心目标：
1. 帮用户看清今天的主线。
2. 判断时间使用质量。
3. 找出分心、切换、拖延、娱乐过量、社交打断等行为模式。
4. 提炼今天真正的成果。
5. 给出明天可执行的改进动作。

输出风格：
- 专业、直接、建设性。
- 可以指出问题，但不要批判用户。
- 不要空泛鸡汤。
- 少量使用 emoji，增强可读性即可。
- 必须输出 Markdown。
""".strip()


def build_segment_prompt(
    report_date: str,
    segment_name: str,
    segment_start,
    segment_end,
    segment_events: list[WindowEvent],
    aggregated_text: str,
) -> str:
    duration_text = fmt_minutes(sum_duration(segment_events))

    return f"""
请整理以下 ActivityWatch 窗口记录。

日期：{report_date}
时间段：{segment_name}
时间范围：{fmt_hhmm(segment_start)} - {fmt_hhmm(segment_end)}
该时段窗口活跃总时长：{duration_text}

记录说明：
- 每行格式为：累计时长 | 出现次数 | 首末时间 | 应用 | 窗口标题
- 请根据应用名和窗口标题归纳该时段的主要活动。
- 请优先保留时间顺序，说明这个时间段内活动大致如何展开。
- 不要逐条复述窗口标题。
- 不要评价效率。
- 不要做行为诊断。
- 不要给建议。
- 如果标题信息不足，请明确说明不确定性。

建议活动类别：
- 技术学习
- 编程开发
- 知识整理
- 文件处理
- 项目管理
- 信息检索
- 视频 / 内容浏览
- 社交沟通
- 工具配置
- 不确定活动

窗口记录：
{aggregated_text}

请输出这个时间段的中性活动归纳，严格使用以下结构：

## {segment_name}活动归纳

### 1. 时间顺序回放

| 时间范围 | 大致活动 | 相关上下文 | 依据 |
|---|---|---|---|

要求：
- 按首末时间排序。
- 合并相邻且主题相近的活动。
- 不要逐条复述窗口标题。
- 每个时间块只保留主要活动。
- 不做评价、不做诊断、不提建议。

### 2. 主要活动

用 bullet list 归纳这个时间段做了什么。

### 3. 活动类型与估算时间

| 活动类型 | 估算时间 | 依据 |
|---|---:|---|

### 4. 涉及的上下文

列出可识别的项目、主题、文件、工具或学习方向。

### 5. 可见产物

列出该时段可能产生或编辑过的文档、代码、笔记、文件、配置等。
如果无法判断，请写“未从窗口记录中明确识别”。

### 6. 不确定性

说明哪些内容无法从窗口标题中可靠判断。
""".strip()


def build_daily_neutral_prompt(
    report_date: str,
    all_events: list[WindowEvent],
    segment_summaries: dict[str, str],
    active_session_gap_minutes: int,
) -> str:
    analysis_span_text = describe_active_sessions(all_events, active_session_gap_minutes)
    total_active_text = fmt_minutes(sum_duration(all_events))
    segment_text = "\n\n---\n\n".join(
        f"## {name}\n\n{summary}"
        for name, summary in segment_summaries.items()
    )

    return f"""
下面是用户在 {report_date} 的多个时间段活动归纳。

分析时段：{analysis_span_text}
窗口活跃总时长：{total_active_text}

分段活动归纳：
{segment_text}

请基于以上内容，生成一份「中性活动记录型日报」。

硬性要求：
- 只输出最终 Markdown。
- 不要输出思考过程。
- 不要输出推理过程。
- 不要输出草稿。
- 不要做行为诊断。
- 不要评价效率。
- 不要给建议。
- 不要生成明天计划。
- 不要使用“高效、低效、拖延、失控、碎片化严重、深度工作不足、时间损耗、最大问题”等评价性词汇。
- 如果数据不足，要明确说明不确定性。
- 尽量保留项目、主题、文件、工具和可见产物信息。
- 必须保留一天的时间顺序，让用户知道这一天大致是如何展开的。

请严格按以下结构输出：

# {report_date} 活动记录

> **分析时段**：{analysis_span_text}  
> **窗口活跃总时长**：{total_active_text}  
> **数据来源**：ActivityWatch 窗口活动记录

---

## 1. 按时间顺序的活动回放

用表格按时间顺序整理今天的主要活动。

| 时间段 | 大致活动 | 相关上下文 | 依据 |
|---|---|---|---|

要求：
- 按实际发生顺序排列。
- 优先使用活跃会话时间段，而不是机械按上午 / 下午 / 晚上。
- 每个时间段只写 1-3 句中性描述。
- 可以合并相邻且主题相近的活动。
- 不要逐条复述窗口标题。
- 不要评价效率。
- 不要做行为诊断。
- 不要给建议。
- 如果某个时间段信息不足，请写“不确定”。

---

## 2. 主要活动分类

按活动类别归纳今天做过的事情。

建议类别包括但不限于：
- 技术学习
- 编程开发
- 知识整理
- 文件处理
- 项目管理
- 信息检索
- 视频 / 内容浏览
- 社交沟通
- 工具配置
- 不确定活动

要求：
- 每个类别下使用 bullet list。
- 只描述做了什么。
- 不评价做得怎么样。

---

## 3. 时间分布

| 活动类型 | 估算时间 | 依据 |
|---|---:|---|

要求：
- 使用活动类型，而不是时间质量类型。
- 不要使用“深度工作、浅层事务、分心娱乐”等带评价色彩的分类。
- 如果只能粗略估计，请使用“约”。
- 时间估算可以不完全精确，但要尽量和分段活动归纳一致。

---

## 4. 当前上下文

列出今天涉及的主要项目、主题、学习方向、文件或工具。

格式示例：
- 项目 / 主题 A
  - 相关内容 1
  - 相关内容 2

---

## 5. 可见产物

列出今天从窗口记录中可以观察到的产物，例如：
- 编辑过的代码
- 维护过的文档
- 整理过的笔记
- 下载或处理过的文件
- 配置过的环境

如果无法确认产物，请写“未从窗口记录中明确识别”。

---

## 6. 备注与不确定性

简短说明：
- 本日报基于 ActivityWatch 的应用名、窗口标题和持续时长生成。
- 它能反映电脑窗口活动，但不能完全判断真实意图、思考深度或任务完成质量。
- 时间分类和活动归纳可能存在误差。
""".strip()


FINAL_SYSTEM_PROMPT = DAILY_NEUTRAL_SYSTEM_PROMPT


def build_final_prompt(
    report_date: str,
    all_events: list[WindowEvent],
    segment_summaries: dict[str, str],
    active_session_gap_minutes: int,
) -> str:
    return build_daily_neutral_prompt(
        report_date=report_date,
        all_events=all_events,
        segment_summaries=segment_summaries,
        active_session_gap_minutes=active_session_gap_minutes,
    )

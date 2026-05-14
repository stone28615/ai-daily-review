from __future__ import annotations

import argparse

from .activitywatch import ActivityWatchClient
from .config import load_config
from .date_utils import parse_target_date
from .llm import MiniMaxClient
from .logging_utils import log
from .reporting import DailyReportService
from .weekly import WeeklyReportService


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="基于 ActivityWatch + MiniMax 生成日报和周报")
    parser.add_argument(
        "-d",
        "--date",
        help="指定日报日期，格式 YYYY-MM-DD；也可用 today / yesterday / y",
        default=None,
    )
    parser.add_argument(
        "--no-ai",
        action="store_true",
        help="只生成聚合与调试产物，不调用 MiniMax",
    )

    subparsers = parser.add_subparsers(dest="command")
    weekly_parser = subparsers.add_parser("weekly", help="生成周报")
    weekly_parser.add_argument("--start", required=True, help="周报开始日期，格式 YYYY-MM-DD")
    weekly_parser.add_argument("--end", required=True, help="周报结束日期，格式 YYYY-MM-DD")
    weekly_parser.add_argument(
        "--no-ai",
        action="store_true",
        help="只拼接周报 prompt 和调试产物，不调用 MiniMax",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    config = load_config()
    llm_client = MiniMaxClient(config)

    try:
        if args.command == "weekly":
            service = WeeklyReportService(config=config, llm_client=llm_client)
            output_file = service.generate(
                week_start=parse_target_date(args.start),
                week_end=parse_target_date(args.end),
                no_ai=args.no_ai,
            )
            print("\n完成")
            print(f"周报文件：{output_file}")
            return

        target_day = parse_target_date(args.date)
        service = DailyReportService(
            config=config,
            aw_client=ActivityWatchClient(config),
            llm_client=llm_client,
        )
        output_file = service.generate(target_day, no_ai=args.no_ai)
        print("\n完成")
        print(f"日报文件：{output_file}")
    except Exception as exc:
        log(f"运行失败: {exc}")
        raise

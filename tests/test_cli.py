from daily_review_app.cli import build_parser


def test_daily_args_still_parse() -> None:
    parser = build_parser()
    args = parser.parse_args(["--date", "2026-04-28", "--no-ai"])

    assert args.command is None
    assert args.date == "2026-04-28"
    assert args.no_ai is True


def test_daily_args_default_to_none_without_prompt_flag() -> None:
    parser = build_parser()
    args = parser.parse_args([])

    assert args.command is None
    assert args.date is None
    assert args.no_ai is False


def test_weekly_args_parse() -> None:
    parser = build_parser()
    args = parser.parse_args(["weekly", "--start", "2026-04-27", "--end", "2026-05-03", "--no-ai"])

    assert args.command == "weekly"
    assert args.start == "2026-04-27"
    assert args.end == "2026-05-03"
    assert args.no_ai is True

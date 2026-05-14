from datetime import date

import pytest

from daily_review_app.date_utils import parse_target_date


def test_parse_target_date_supports_absolute_date() -> None:
    assert parse_target_date("2026-04-28") == date(2026, 4, 28)


def test_parse_target_date_rejects_invalid_format() -> None:
    with pytest.raises(ValueError):
        parse_target_date("2026/04/28")

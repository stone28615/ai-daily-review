from pathlib import Path

from daily_review_app.text_utils import redact_window_title


def test_redact_window_title_masks_sensitive_keyword() -> None:
    assert redact_window_title("招商银行 登录页", ("登录", "密码")) == "[REDACTED_TITLE]"


def test_gitignore_covers_sensitive_runtime_artifacts() -> None:
    gitignore = Path(".gitignore").read_text(encoding="utf-8")

    assert ".env" in gitignore
    assert "raw/" in gitignore
    assert "reports/" in gitignore
    assert "logs/" in gitignore

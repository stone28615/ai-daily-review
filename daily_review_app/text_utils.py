from __future__ import annotations

import re

from .config import AppConfig


def clean_title(title: str, max_title_length: int) -> str:
    title = re.sub(r"\s+", " ", title or "").strip()
    if len(title) > max_title_length:
        title = title[:max_title_length] + "..."
    return title


def redact_text(text: str) -> str:
    text = re.sub(r"\b[\w.+-]+@[\w.-]+\.\w+\b", "[REDACTED_EMAIL]", text)
    text = re.sub(r"\b1[3-9]\d{9}\b", "[REDACTED_PHONE]", text)
    text = re.sub(r"\b\d{15,19}\b", "[REDACTED_NUMBER]", text)
    return text


def redact_window_title(title: str, sensitive_keywords: tuple[str, ...]) -> str:
    cleaned = redact_text(title)
    lowered = cleaned.lower()
    for keyword in sensitive_keywords:
        if keyword.lower() in lowered:
            return "[REDACTED_TITLE]"
    return cleaned


def redact_event(app: str, title: str, sensitive_keywords: tuple[str, ...]) -> dict[str, str]:
    return {
        "app": app,
        "title": redact_window_title(title, sensitive_keywords),
    }


def is_sensitive_event(app: str, title: str, config: AppConfig) -> bool:
    text = f"{app} {title}".lower()

    for app_name in config.sensitive_apps:
        if app_name.lower() in app.lower():
            return True

    for keyword in config.sensitive_keywords:
        if keyword.lower() in text:
            return True

    return False


def is_ignored_app(app: str, config: AppConfig) -> bool:
    return app.strip().lower() in {item.lower() for item in config.ignored_apps}


def clean_model_output(text: str) -> str:
    if not text:
        return text

    text = re.sub(r"<think\b[^>]*>.*?</think>", "", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"<think\b[^>]*>.*", "", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"</?think\b[^>]*>", "", text, flags=re.IGNORECASE)

    cleaned_lines = []
    banned_prefixes = (
        "thinking:",
        "think:",
        "思考过程:",
        "推理过程:",
        "chain of thought:",
        "reasoning:",
    )

    for line in text.splitlines():
        stripped = line.strip().lower()
        if any(stripped.startswith(prefix) for prefix in banned_prefixes):
            continue
        cleaned_lines.append(line)

    return "\n".join(cleaned_lines).strip()

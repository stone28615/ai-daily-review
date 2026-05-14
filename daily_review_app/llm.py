from __future__ import annotations

import json
import time

import requests

from .config import AppConfig
from .logging_utils import log
from .text_utils import clean_model_output


class MiniMaxClient:
    def __init__(self, config: AppConfig) -> None:
        self.config = config

    def generate(self, prompt: str, system_prompt: str, temperature: float = 1.0) -> str:
        if not self.config.minimax_api_key:
            raise RuntimeError("缺少 MINIMAX_API_KEY，请检查 .env 文件。")

        url = f"{self.config.minimax_base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.config.minimax_api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.config.minimax_model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": prompt},
            ],
            "temperature": temperature,
            "reasoning_split": True,
        }

        attempts = self.config.minimax_max_retries + 1
        last_exception: Exception | None = None

        for attempt in range(1, attempts + 1):
            try:
                response = requests.post(
                    url,
                    headers=headers,
                    json=payload,
                    timeout=self.config.minimax_request_timeout_seconds,
                )
                break
            except requests.exceptions.ReadTimeout as exc:
                last_exception = exc
                if attempt >= attempts:
                    raise
                log(
                    "MiniMax 请求超时，准备重试 "
                    f"({attempt}/{attempts - 1})，timeout={self.config.minimax_request_timeout_seconds}s"
                )
                time.sleep(min(attempt * 2, 5))
        else:
            assert last_exception is not None
            raise last_exception

        try:
            response.raise_for_status()
        except requests.exceptions.HTTPError as exc:
            raise RuntimeError(
                f"MiniMax API 请求失败: {exc}\n响应内容: {response.text[:1000]}"
            ) from exc

        data = response.json()
        choices = data.get("choices") or []
        if not choices:
            raise RuntimeError(f"MiniMax API 返回中没有 choices: {data}")

        content = choices[0].get("message", {}).get("content") or ""
        content = clean_model_output(content)

        if not content:
            raise RuntimeError(
                f"MiniMax 返回内容为空，原始响应: {json.dumps(data, ensure_ascii=False)[:1000]}"
            )

        return content

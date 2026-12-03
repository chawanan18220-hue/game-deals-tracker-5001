"""Make.com Custom Webhook client helpers."""

from typing import Any

import requests

from utils.db import get_config_value


def get_webhook_url() -> str:
    """Return configured Make.com Custom Webhook URL."""
    return get_config_value("MAKE_WEBHOOK_URL")


def get_telegram_chat_id() -> str:
    """Return configured Telegram Chat ID."""
    return get_config_value("TELEGRAM_CHAT_ID")


def is_webhook_configured() -> bool:
    """Return True if MAKE_WEBHOOK_URL is set."""
    url = get_webhook_url()
    return url.startswith("http://") or url.startswith("https://")


def trigger_make_webhook(
    action: str,
    payload: dict[str, Any] | None = None,
    timeout: int = 25,
) -> tuple[bool, str]:
    """Send an action JSON payload to Make.com Custom Webhook."""
    url = get_webhook_url()
    if not is_webhook_configured():
        return False, "ยังไม่ได้ตั้งค่า MAKE_WEBHOOK_URL ในไฟล์ .env"

    body: dict[str, Any] = {"action": action}
    if payload:
        body.update(payload)

    if "chat_id" not in body:
        chat_id = get_telegram_chat_id()
        if chat_id:
            body["chat_id"] = chat_id

    try:
        response = requests.post(
            url,
            json=body,
            timeout=timeout,
            headers={"User-Agent": "GameDealsTracker/1.0"},
        )
        if 200 <= response.status_code < 300:
            reply_text = response.text.strip() or "Accepted"
            return True, f"ส่งคำสั่ง '{action}' สำเร็จ (HTTP {response.status_code}: {reply_text})"
        return False, f"Make.com ตอบกลับ HTTP {response.status_code}: {response.text[:200]}"
    except requests.RequestException as exc:
        return False, f"เชื่อมต่อ Make.com Webhook ไม่สำเร็จ: {exc}"

"""
Telegram monitor using Telethon.

Connects to Telegram, listens for new messages in the configured channels,
persists every message, and flags raffle announcements.

Usage (standalone):
    python -m monitor.telegram_client
"""

import asyncio
import logging
from datetime import datetime, timezone

from telethon import TelegramClient, events
from telethon.tl.types import Channel, Chat, User

from app import create_app
from app.config import Config
from app.models.message import save_message
from app.models.raffle import save_raffle_result
from monitor.raffle_detector import detect_raffle

logger = logging.getLogger(__name__)


def _get_chat_title(chat: Channel | Chat | User | None) -> str:
    """Extract a human-readable title from a Telethon chat entity."""
    if chat is None:
        return "Unknown"
    if hasattr(chat, "title"):
        return chat.title or "Unknown"
    # User entity
    parts = [getattr(chat, "first_name", "") or "", getattr(chat, "last_name", "") or ""]
    return " ".join(p for p in parts if p).strip() or "Unknown"


async def run_monitor(config: Config = Config) -> None:
    """Start the Telethon client and block until disconnected."""
    flask_app = create_app(config)

    client = TelegramClient(
        "telegram_monitor",
        config.TELEGRAM_API_ID,
        config.TELEGRAM_API_HASH,
    )

    channels = config.TELEGRAM_CHANNELS

    @client.on(events.NewMessage(chats=channels if channels else None))
    async def on_new_message(event: events.NewMessage.Event) -> None:
        message = event.message
        text: str = message.text or ""
        chat = await event.get_chat()
        chat_id: int = event.chat_id
        chat_title: str = _get_chat_title(chat)
        sender_id: int | None = message.sender_id
        message_id: int = message.id
        date: datetime = message.date.replace(tzinfo=timezone.utc) if message.date else datetime.now(timezone.utc)

        logger.info("[%s] New message #%d from %s", chat_title, message_id, sender_id)

        with flask_app.app_context():
            save_message(
                chat_id=chat_id,
                chat_title=chat_title,
                message_id=message_id,
                sender_id=sender_id,
                text=text,
                date=date,
            )

            matched_keywords = detect_raffle(text)
            if matched_keywords:
                logger.info(
                    "[%s] Raffle detected in message #%d (keywords: %s)",
                    chat_title,
                    message_id,
                    matched_keywords,
                )
                save_raffle_result(
                    chat_id=chat_id,
                    chat_title=chat_title,
                    message_id=message_id,
                    message_text=text,
                    keywords=matched_keywords,
                    date=date,
                )

    await client.start(phone=config.TELEGRAM_PHONE)
    logger.info("Telegram monitor started. Listening for new messages …")
    await client.run_until_disconnected()


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    asyncio.run(run_monitor())

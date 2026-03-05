"""
Message model helpers for MongoDB.

Schema stored in the ``messages`` collection:
{
    "_id":        ObjectId,
    "chat_id":    int,       # Telegram chat/channel ID
    "chat_title": str,       # Human-readable chat name
    "message_id": int,       # Telegram message ID
    "sender_id":  int | None,
    "text":       str,
    "date":       datetime,  # UTC timestamp from Telegram
    "created_at": datetime,  # UTC timestamp of insertion
}
"""

from datetime import datetime, timezone
from typing import Any

from bson import ObjectId

from app.extensions import mongo


def save_message(
    chat_id: int,
    chat_title: str,
    message_id: int,
    sender_id: int | None,
    text: str,
    date: datetime,
) -> ObjectId:
    """Persist a Telegram message to MongoDB and return its ``_id``."""
    doc: dict[str, Any] = {
        "chat_id": chat_id,
        "chat_title": chat_title,
        "message_id": message_id,
        "sender_id": sender_id,
        "text": text,
        "date": date,
        "created_at": datetime.now(timezone.utc),
    }
    result = mongo.db.messages.insert_one(doc)
    return result.inserted_id


def get_messages(
    chat_id: int | None = None,
    limit: int = 50,
    skip: int = 0,
) -> list[dict[str, Any]]:
    """Return a list of messages, optionally filtered by ``chat_id``."""
    query: dict[str, Any] = {}
    if chat_id is not None:
        query["chat_id"] = chat_id

    cursor = (
        mongo.db.messages.find(query)
        .sort("date", -1)
        .skip(skip)
        .limit(limit)
    )
    docs = []
    for doc in cursor:
        doc["_id"] = str(doc["_id"])
        docs.append(doc)
    return docs

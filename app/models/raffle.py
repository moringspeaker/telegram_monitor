"""
Raffle result model helpers for MongoDB.

Schema stored in the ``raffle_results`` collection:
{
    "_id":          ObjectId,
    "chat_id":      int,       # Telegram chat/channel ID
    "chat_title":   str,
    "message_id":   int,       # Source message ID
    "message_text": str,       # Full raffle message text
    "keywords":     list[str], # Matched raffle keywords
    "date":         datetime,  # UTC timestamp from Telegram
    "created_at":   datetime,  # UTC timestamp of insertion
}
"""

from datetime import datetime, timezone
from typing import Any

from bson import ObjectId

from app.extensions import mongo


def save_raffle_result(
    chat_id: int,
    chat_title: str,
    message_id: int,
    message_text: str,
    keywords: list[str],
    date: datetime,
) -> ObjectId:
    """Persist a detected raffle event to MongoDB and return its ``_id``."""
    doc: dict[str, Any] = {
        "chat_id": chat_id,
        "chat_title": chat_title,
        "message_id": message_id,
        "message_text": message_text,
        "keywords": keywords,
        "date": date,
        "created_at": datetime.now(timezone.utc),
    }
    result = mongo.db.raffle_results.insert_one(doc)
    return result.inserted_id


def get_raffle_results(
    chat_id: int | None = None,
    limit: int = 50,
    skip: int = 0,
) -> list[dict[str, Any]]:
    """Return a list of raffle results, optionally filtered by ``chat_id``."""
    query: dict[str, Any] = {}
    if chat_id is not None:
        query["chat_id"] = chat_id

    cursor = (
        mongo.db.raffle_results.find(query)
        .sort("date", -1)
        .skip(skip)
        .limit(limit)
    )
    docs = []
    for doc in cursor:
        doc["_id"] = str(doc["_id"])
        docs.append(doc)
    return docs

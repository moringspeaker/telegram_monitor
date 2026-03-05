from flask import Blueprint, jsonify, request

from app.models.raffle import get_raffle_results

bp = Blueprint("raffles", __name__)


@bp.get("/")
def list_raffle_results():
    """
    Return stored raffle detection results.

    Query parameters:
        chat_id (int, optional): Filter by Telegram chat ID.
        limit   (int, optional): Maximum records to return (default 50, max 200).
        skip    (int, optional): Number of records to skip for pagination.
    """
    chat_id = request.args.get("chat_id", type=int)
    limit = min(request.args.get("limit", 50, type=int), 200)
    skip = max(request.args.get("skip", 0, type=int), 0)

    results = get_raffle_results(chat_id=chat_id, limit=limit, skip=skip)
    return jsonify({"count": len(results), "raffle_results": results})

"""
Tests for Flask API routes.

MongoDB calls are patched so no real database connection is required.
"""

from unittest.mock import patch

import pytest

from app import create_app
from app.config import TestingConfig


@pytest.fixture()
def client():
    app = create_app(TestingConfig)
    app.config["TESTING"] = True
    # Patch PyMongo so we don't need a real MongoDB instance
    with patch("app.extensions.mongo.init_app"):
        with app.test_client() as c:
            yield c


# ---------------------------------------------------------------------------
# /api/messages/
# ---------------------------------------------------------------------------

class TestMessagesRoute:
    def test_returns_json(self, client):
        with patch("app.routes.messages.get_messages", return_value=[]):
            response = client.get("/api/messages/")
        assert response.status_code == 200
        assert response.is_json

    def test_empty_response_structure(self, client):
        with patch("app.routes.messages.get_messages", return_value=[]):
            data = client.get("/api/messages/").get_json()
        assert data["count"] == 0
        assert data["messages"] == []

    def test_returns_messages(self, client):
        fake_messages = [
            {"_id": "abc", "chat_title": "Test", "text": "hello", "date": "2024-01-01"}
        ]
        with patch("app.routes.messages.get_messages", return_value=fake_messages):
            data = client.get("/api/messages/").get_json()
        assert data["count"] == 1
        assert data["messages"][0]["text"] == "hello"

    def test_chat_id_query_param_forwarded(self, client):
        with patch("app.routes.messages.get_messages", return_value=[]) as mock:
            client.get("/api/messages/?chat_id=123")
        mock.assert_called_once_with(chat_id=123, limit=50, skip=0)

    def test_limit_capped_at_200(self, client):
        with patch("app.routes.messages.get_messages", return_value=[]) as mock:
            client.get("/api/messages/?limit=999")
        _, kwargs = mock.call_args
        assert kwargs["limit"] == 200

    def test_negative_skip_becomes_zero(self, client):
        with patch("app.routes.messages.get_messages", return_value=[]) as mock:
            client.get("/api/messages/?skip=-10")
        _, kwargs = mock.call_args
        assert kwargs["skip"] == 0


# ---------------------------------------------------------------------------
# /api/raffles/
# ---------------------------------------------------------------------------

class TestRafflesRoute:
    def test_returns_json(self, client):
        with patch("app.routes.raffles.get_raffle_results", return_value=[]):
            response = client.get("/api/raffles/")
        assert response.status_code == 200
        assert response.is_json

    def test_empty_response_structure(self, client):
        with patch("app.routes.raffles.get_raffle_results", return_value=[]):
            data = client.get("/api/raffles/").get_json()
        assert data["count"] == 0
        assert data["raffle_results"] == []

    def test_returns_raffle_results(self, client):
        fake = [{"_id": "xyz", "chat_title": "Giveaway", "keywords": ["raffle"]}]
        with patch("app.routes.raffles.get_raffle_results", return_value=fake):
            data = client.get("/api/raffles/").get_json()
        assert data["count"] == 1
        assert data["raffle_results"][0]["keywords"] == ["raffle"]

    def test_chat_id_query_param_forwarded(self, client):
        with patch("app.routes.raffles.get_raffle_results", return_value=[]) as mock:
            client.get("/api/raffles/?chat_id=456")
        mock.assert_called_once_with(chat_id=456, limit=50, skip=0)

    def test_limit_capped_at_200(self, client):
        with patch("app.routes.raffles.get_raffle_results", return_value=[]) as mock:
            client.get("/api/raffles/?limit=500")
        _, kwargs = mock.call_args
        assert kwargs["limit"] == 200

"""
run.py – entry point for the Telegram Monitor application.

Starts the Telethon monitor (async) and the Flask API server concurrently so
that the application can run continuously as a single process.

Usage:
    python run.py
"""

import asyncio
import logging
import threading

from dotenv import load_dotenv

load_dotenv()  # Load .env before importing app modules that read os.getenv

from app import create_app  # noqa: E402
from app.config import Config  # noqa: E402
from monitor.telegram_client import run_monitor  # noqa: E402

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

logger = logging.getLogger(__name__)


def start_flask(flask_app, host: str, port: int) -> None:
    """Run the Flask development server in a daemon thread."""
    flask_app.run(host=host, port=port, use_reloader=False)


def main() -> None:
    flask_app = create_app(Config)
    host = Config.FLASK_HOST
    port = Config.FLASK_PORT

    # Start Flask in a background thread so the main thread can run asyncio
    flask_thread = threading.Thread(
        target=start_flask, args=(flask_app, host, port), daemon=True
    )
    flask_thread.start()
    logger.info("Flask API server started on http://%s:%d", host, port)

    # Run the Telegram monitor on the main async event loop
    asyncio.run(run_monitor(Config))


if __name__ == "__main__":
    main()

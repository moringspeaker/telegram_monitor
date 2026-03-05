from flask import Flask

from .config import Config
from .extensions import mongo


def create_app(config_object: object = Config) -> Flask:
    """Application factory that creates and configures the Flask app."""
    app = Flask(__name__)
    app.config.from_object(config_object)

    # Initialise extensions
    mongo.init_app(app)

    # Register blueprints
    from .routes.messages import bp as messages_bp
    from .routes.raffles import bp as raffles_bp

    app.register_blueprint(messages_bp, url_prefix="/api/messages")
    app.register_blueprint(raffles_bp, url_prefix="/api/raffles")

    return app

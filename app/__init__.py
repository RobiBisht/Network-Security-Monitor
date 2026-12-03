from flask import Flask

from config import Config
from app.database.db import init_db


def create_app():

    # Create Flask application
    app = Flask(__name__)

    # Load configuration
    app.config.from_object(Config)

    # Initialize database
    init_db(app.config["DATABASE"])

    # Register backend routes
    from app.routes import main

    app.register_blueprint(main)

    return app

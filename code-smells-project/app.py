"""Composition root."""
import logging

from flask import Flask
from flask_cors import CORS

from config.settings import load_settings
from database import close_db, init_db
from middlewares.error_handler import register_error_handlers
from routes import register_routes

logger = logging.getLogger(__name__)


def create_app():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    app = Flask(__name__)
    app.config.update(load_settings())
    if app.config["CORS_ORIGINS"]:
        CORS(app, origins=app.config["CORS_ORIGINS"])
    app.teardown_appcontext(close_db)
    register_error_handlers(app)
    register_routes(app)
    init_db(app.config)
    return app


if __name__ == "__main__":
    app = create_app()
    logger.info("Servidor em http://localhost:%s", app.config["PORT"])
    app.run(host=app.config["HOST"], port=app.config["PORT"], debug=app.config["DEBUG"])

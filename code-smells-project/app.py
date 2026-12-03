"""Composition root: configuração, banco, middlewares e rotas."""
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
    CORS(app, origins=app.config["CORS_ORIGINS"])

    init_db(app.config)
    app.teardown_appcontext(close_db)
    register_error_handlers(app)
    register_routes(app)

    if not app.config["ADMIN_TOKEN"]:
        logger.warning("ADMIN_TOKEN não definido: rotas administrativas comuns estão abertas")
    return app


if __name__ == "__main__":
    application = create_app()
    logger.info("Servidor iniciado em http://localhost:%s", application.config["PORT"])
    application.run(host=application.config["HOST"], port=application.config["PORT"],
                    debug=application.config["DEBUG"])

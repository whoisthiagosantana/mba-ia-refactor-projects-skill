"""Composition root: cria a aplicação, lê a configuração e registra as camadas."""
import logging

from flask import Flask
from flask_cors import CORS

from config import load_config
from database import db
from middlewares.error_handler import register_error_handlers
from routes.category_routes import category_bp
from routes.report_routes import report_bp
from routes.system_routes import system_bp
from routes.task_routes import task_bp
from routes.user_routes import user_bp

BLUEPRINTS = (system_bp, task_bp, user_bp, category_bp, report_bp)


def create_app(overrides=None):
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s: %(message)s')

    app = Flask(__name__)
    app.config.from_mapping(load_config())
    app.config.update(overrides or {})

    CORS(app, origins=app.config['CORS_ORIGINS'])
    db.init_app(app)
    for blueprint in BLUEPRINTS:
        app.register_blueprint(blueprint)
    register_error_handlers(app)

    if not app.config['ADMIN_TOKEN']:
        app.logger.warning('ADMIN_TOKEN não definido: operações administrativas estão abertas')

    with app.app_context():
        db.create_all()
    return app


if __name__ == '__main__':
    application = create_app()
    application.run(debug=application.config['DEBUG'], host=application.config['HOST'],
                    port=application.config['PORT'])

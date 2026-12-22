"""Composition root: lê a configuração, monta a aplicação e a executa."""
import logging

from flask import Flask
from flask_cors import CORS

from config.settings import LOOPBACK_HOSTS, load_settings
from database import db
from middlewares.error_handler import register_error_handlers
from routes.category_routes import category_bp
from routes.report_routes import report_bp
from routes.system_routes import system_bp
from routes.task_routes import task_bp
from routes.user_routes import user_bp


def create_app(overrides=None):
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s: %(message)s')

    app = Flask(__name__)
    app.config.update(load_settings())
    app.config.update(overrides or {})

    if app.config['CORS_ORIGINS']:
        CORS(app, origins=app.config['CORS_ORIGINS'])
    db.init_app(app)
    register_error_handlers(app)

    for blueprint in (system_bp, task_bp, user_bp, report_bp, category_bp):
        app.register_blueprint(blueprint)

    with app.app_context():
        db.create_all()
    return app


if __name__ == '__main__':
    application = create_app()
    host, debug = application.config['HOST'], application.config['DEBUG']
    # o depurador interativo nunca é exposto fora da máquina local
    application.run(host=host, port=application.config['PORT'], debug=debug,
                    use_debugger=debug and host in LOOPBACK_HOSTS)

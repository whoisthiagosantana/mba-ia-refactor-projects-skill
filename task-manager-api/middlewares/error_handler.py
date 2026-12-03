from flask import jsonify
from werkzeug.exceptions import HTTPException

from database import db
from errors import AppError


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def handle_app_error(error):
        return jsonify({'error': error.message}), error.status

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        if isinstance(error, HTTPException):
            return error
        db.session.rollback()
        app.logger.exception('Erro não tratado')
        return jsonify({'error': 'Erro interno'}), 500

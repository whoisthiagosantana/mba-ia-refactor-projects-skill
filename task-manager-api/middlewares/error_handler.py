from flask import jsonify
from werkzeug.exceptions import HTTPException

from database import db
from errors import DomainError


def register_error_handlers(app):
    @app.errorhandler(DomainError)
    def handle_domain_error(error):
        db.session.rollback()
        return jsonify({'error': error.message}), error.status

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):
        if isinstance(error, HTTPException):
            return error
        db.session.rollback()
        app.logger.exception('Erro não tratado')
        return jsonify({'error': 'Erro interno'}), 500

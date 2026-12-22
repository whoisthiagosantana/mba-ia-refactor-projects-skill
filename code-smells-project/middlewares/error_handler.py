from flask import current_app, jsonify
from werkzeug.exceptions import HTTPException

from errors import DomainError


def register_error_handlers(app):
    @app.errorhandler(DomainError)
    def erro_de_dominio(erro):
        corpo = {"erro": erro.mensagem}
        if erro.sucesso is not None:
            corpo["sucesso"] = erro.sucesso
        return jsonify(corpo), erro.status

    @app.errorhandler(OverflowError)
    def numero_fora_da_faixa(_erro):
        # inteiros maiores que o suportado pelo SQLite
        return jsonify({"erro": "Dados inválidos"}), 400

    @app.errorhandler(Exception)
    def erro_inesperado(erro):
        if isinstance(erro, HTTPException):
            return erro
        current_app.logger.error("Erro não tratado", exc_info=erro)
        return jsonify({"erro": "Erro interno"}), 500

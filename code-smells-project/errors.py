"""Erros de domínio, sem dependência de HTTP além do código de status."""


class AppError(Exception):
    status = 400

    def __init__(self, message, with_success_flag=False):
        super().__init__(message)
        self.message = message
        # algumas respostas de erro da API incluem "sucesso": false, outras não
        self.with_success_flag = with_success_flag


class ValidationError(AppError):
    status = 400


class UnauthorizedError(AppError):
    status = 401


class ForbiddenError(AppError):
    status = 403


class NotFoundError(AppError):
    status = 404

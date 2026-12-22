"""Exceções de domínio, sem dependência de HTTP além do código de status."""


class DomainError(Exception):
    def __init__(self, mensagem, status=400, sucesso=None):
        super().__init__(mensagem)
        self.mensagem = mensagem
        self.status = status
        self.sucesso = sucesso

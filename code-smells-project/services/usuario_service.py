from database import transaction
from errors import DomainError
from models import usuario_model


def cadastrar(nome, email, senha):
    with transaction():
        if usuario_model.email_em_uso(email):
            raise DomainError("Email já cadastrado")
        return usuario_model.criar(nome, email, senha)

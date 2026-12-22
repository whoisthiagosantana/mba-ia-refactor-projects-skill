"""Validação de entrada na borda."""
import math

from flask import request

from errors import DomainError
from models import pedido_model, produto_model

VALOR_MAXIMO = 1_000_000_000


def corpo_json(mensagem="Dados inválidos"):
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict) or not dados:
        raise DomainError(mensagem)
    return dados


def _inteiro(valor, minimo):
    return type(valor) is int and minimo <= valor <= VALOR_MAXIMO


def produto(dados):
    for campo, mensagem in (("nome", "Nome é obrigatório"), ("preco", "Preço é obrigatório"),
                            ("estoque", "Estoque é obrigatório")):
        if campo not in dados:
            raise DomainError(mensagem)

    nome, preco, estoque = dados["nome"], dados["preco"], dados["estoque"]
    descricao = dados.get("descricao", "")
    categoria = dados.get("categoria", produto_model.CATEGORIA_PADRAO)

    if type(preco) not in (int, float) or not -VALOR_MAXIMO <= preco <= VALOR_MAXIMO:
        raise DomainError("Preço inválido")
    if preco < 0:
        raise DomainError("Preço não pode ser negativo")
    if type(estoque) is int and estoque < 0:
        raise DomainError("Estoque não pode ser negativo")
    if not _inteiro(estoque, 0):
        raise DomainError("Estoque inválido")
    if not isinstance(nome, str):
        raise DomainError("Nome inválido")
    if len(nome) < produto_model.NOME_MINIMO:
        raise DomainError("Nome muito curto")
    if len(nome) > produto_model.NOME_MAXIMO:
        raise DomainError("Nome muito longo")
    if not isinstance(descricao, str):
        raise DomainError("Descrição inválida")
    if categoria not in produto_model.CATEGORIAS_VALIDAS:
        raise DomainError("Categoria inválida. Válidas: " + str(list(produto_model.CATEGORIAS_VALIDAS)))

    return {"nome": nome, "descricao": descricao, "preco": preco, "estoque": estoque,
            "categoria": categoria}


def preco_de_filtro(texto):
    if not texto:
        return None
    try:
        valor = float(texto)
    except ValueError:
        raise DomainError("Preço inválido") from None
    if not math.isfinite(valor):
        raise DomainError("Preço inválido")
    return valor


def textos_obrigatorios(dados, campos, mensagem):
    valores = [dados.get(campo) for campo in campos]
    if not all(isinstance(valor, str) and valor for valor in valores):
        raise DomainError(mensagem)
    return valores


def pedido(dados):
    usuario_id = dados.get("usuario_id")
    itens = dados.get("itens", [])
    if not usuario_id:
        raise DomainError("Usuario ID é obrigatório")
    if not _inteiro(usuario_id, 1):
        raise DomainError("Usuario ID inválido")
    if not isinstance(itens, list) or not itens:
        raise DomainError("Pedido deve ter pelo menos 1 item")
    for item in itens:
        if not isinstance(item, dict) or not _inteiro(item.get("produto_id"), 1):
            raise DomainError("Item inválido")
        if not _inteiro(item.get("quantidade"), 1):
            raise DomainError("Quantidade inválida")
    return usuario_id, itens


def status(dados):
    novo_status = dados.get("status")
    if novo_status not in pedido_model.STATUS_VALIDOS:
        raise DomainError("Status inválido")
    return novo_status

"""Validação da entrada na borda HTTP."""
import math
import re

from flask import request

from database import INTEIRO_MAXIMO
from errors import ValidationError
from models import pedido_model, produto_model

DADOS_INVALIDOS = "Dados inválidos"
EMAIL_REGEX = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def corpo_json():
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict) or not dados:
        raise ValidationError(DADOS_INVALIDOS)
    return dados


def corpo_json_opcional():
    """Para rotas em que o corpo vazio tem mensagem própria de campo ausente."""
    dados = request.get_json(silent=True)
    if not isinstance(dados, dict):
        raise ValidationError(DADOS_INVALIDOS)
    return dados


def _numero(valor, mensagem):
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ValidationError(mensagem)
    if isinstance(valor, int) and abs(valor) > INTEIRO_MAXIMO:
        raise ValidationError(mensagem)
    if not math.isfinite(valor):
        raise ValidationError(mensagem)
    return valor


def _inteiro(valor, mensagem):
    if isinstance(valor, bool) or not isinstance(valor, int) or abs(valor) > INTEIRO_MAXIMO:
        raise ValidationError(mensagem)
    return valor


def _identificador(valor, mensagem):
    """Aceita inteiro positivo, também quando enviado como texto."""
    if isinstance(valor, str) and valor.isascii() and valor.isdigit():
        valor = int(valor)
    if _inteiro(valor, mensagem) <= 0:
        raise ValidationError(mensagem)
    return valor


def produto(dados):
    """Mesma regra para criação e atualização."""
    for campo, rotulo in (("nome", "Nome é obrigatório"), ("preco", "Preço é obrigatório"),
                          ("estoque", "Estoque é obrigatório")):
        if campo not in dados:
            raise ValidationError(rotulo)

    nome = dados["nome"]
    descricao = dados.get("descricao", "")
    categoria = dados.get("categoria", produto_model.CATEGORIA_PADRAO)
    preco = _numero(dados["preco"], "Preço inválido")
    estoque = _inteiro(dados["estoque"], "Estoque inválido")

    if preco < 0:
        raise ValidationError("Preço não pode ser negativo")
    if estoque < 0:
        raise ValidationError("Estoque não pode ser negativo")
    if not isinstance(nome, str):
        raise ValidationError("Nome inválido")
    if len(nome) < produto_model.NOME_MIN:
        raise ValidationError("Nome muito curto")
    if len(nome) > produto_model.NOME_MAX:
        raise ValidationError("Nome muito longo")
    if not isinstance(descricao, str):
        raise ValidationError("Descrição inválida")
    if categoria not in produto_model.CATEGORIAS_VALIDAS:
        raise ValidationError("Categoria inválida. Válidas: " + str(list(produto_model.CATEGORIAS_VALIDAS)))

    return {"nome": nome, "descricao": descricao, "preco": preco, "estoque": estoque, "categoria": categoria}


def preco_da_busca(nome_parametro):
    texto = request.args.get(nome_parametro)
    if not texto:
        return None
    mensagem = f"Parâmetro {nome_parametro} inválido"
    try:
        valor = float(texto)
    except ValueError:
        raise ValidationError(mensagem) from None
    return _numero(valor, mensagem)


def novo_usuario(dados):
    nome = dados.get("nome", "")
    email = dados.get("email", "")
    senha = dados.get("senha", "")
    if not nome or not email or not senha:
        raise ValidationError("Nome, email e senha são obrigatórios")
    if not all(isinstance(valor, str) for valor in (nome, email, senha)):
        raise ValidationError(DADOS_INVALIDOS)
    if not EMAIL_REGEX.match(email):
        raise ValidationError("Email inválido")
    return nome, email, senha


def credenciais(dados):
    email = dados.get("email", "")
    senha = dados.get("senha", "")
    if not email or not senha or not isinstance(email, str) or not isinstance(senha, str):
        raise ValidationError("Email e senha são obrigatórios")
    return email, senha


def novo_pedido(dados):
    usuario_id = dados.get("usuario_id")
    itens = dados.get("itens", [])
    if not usuario_id:
        raise ValidationError("Usuario ID é obrigatório")
    if not itens:
        raise ValidationError("Pedido deve ter pelo menos 1 item")
    usuario_id = _identificador(usuario_id, "Usuario ID inválido")
    if not isinstance(itens, list):
        raise ValidationError("Itens inválidos")
    return usuario_id, [_item(item) for item in itens]


def _item(item):
    if not isinstance(item, dict):
        raise ValidationError("Item inválido")
    produto_id = _identificador(item.get("produto_id"), "Produto ID inválido")
    quantidade = _inteiro(item.get("quantidade"), "Quantidade inválida")
    if quantidade <= 0:
        raise ValidationError("Quantidade inválida")
    return {"produto_id": produto_id, "quantidade": quantidade}


def status_pedido(dados):
    status = dados.get("status", "")
    if status not in pedido_model.STATUS_VALIDOS:
        raise ValidationError("Status inválido")
    return status

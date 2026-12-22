from models import pedido_model

# (faturamento mínimo exclusivo, percentual de desconto), da maior faixa para a menor
FAIXAS_DE_DESCONTO = ((10000, 0.10), (5000, 0.05), (1000, 0.02))


def _desconto(faturamento):
    for minimo, percentual in FAIXAS_DE_DESCONTO:
        if faturamento > minimo:
            return faturamento * percentual
    return 0


def vendas():
    linhas = pedido_model.totais_por_status()
    quantidades = {linha["status"]: linha["quantidade"] for linha in linhas}
    total_pedidos = sum(quantidades.values())
    faturamento = sum(linha["total"] or 0 for linha in linhas)
    desconto = _desconto(faturamento)
    return {
        "total_pedidos": total_pedidos,
        "faturamento_bruto": round(faturamento, 2),
        "desconto_aplicavel": round(desconto, 2),
        "faturamento_liquido": round(faturamento - desconto, 2),
        "pedidos_pendentes": quantidades.get(pedido_model.STATUS_PENDENTE, 0),
        "pedidos_aprovados": quantidades.get(pedido_model.STATUS_APROVADO, 0),
        "pedidos_cancelados": quantidades.get(pedido_model.STATUS_CANCELADO, 0),
        "ticket_medio": round(faturamento / total_pedidos, 2) if total_pedidos > 0 else 0,
    }

from routes import pedido_routes, produto_routes, relatorio_routes, sistema_routes, usuario_routes

_MODULOS = (produto_routes, usuario_routes, pedido_routes, relatorio_routes, sistema_routes)


def register_routes(app):
    for modulo in _MODULOS:
        app.register_blueprint(modulo.bp)

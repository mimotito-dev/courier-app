import pytest
from courier import create_app

@pytest.fixture
def app(tmp_path):
    return create_app({"TESTING": True, "DATABASE": str(tmp_path / "test.db")})

@pytest.fixture
def client(app):
    return app.test_client()

def crear_cliente(client, doc="12345678"):
    return client.post("/clientes", data={"nombre": "Ana Pérez", "tipo_doc": "DNI", "nro_doc": doc,
                                          "telefono": "999", "correo": "a@x.com"}, follow_redirects=True)

def crear_pedido(client):
    crear_cliente(client)
    return client.post("/pedidos", data={"cliente_id": 1, "destinatario": "Luis Gómez", "origen": "Lima",
                                         "destino": "Cusco", "descripcion": "Caja de libros"}, follow_redirects=True)

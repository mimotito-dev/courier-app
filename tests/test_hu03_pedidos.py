from conftest import crear_pedido, crear_cliente
import re

def test_cp07_pedido_genera_codigo_y_estado_registrado(client):
    r = crear_pedido(client)
    html = r.get_data(as_text=True)
    assert re.search(r"CR-[0-9A-F]{8}", html)
    assert "Registrado" in html

def test_cp08_pedido_sin_destinatario_rechazado(client):
    crear_cliente(client)
    r = client.post("/pedidos", data={"cliente_id": 1, "destinatario": "", "origen": "Lima",
                                      "destino": "Cusco", "descripcion": "Caja"}, follow_redirects=True)
    assert "obligatorios" in r.get_data(as_text=True)

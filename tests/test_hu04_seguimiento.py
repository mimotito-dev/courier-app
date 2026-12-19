from conftest import crear_pedido
import re

def test_cp09_codigo_valido_muestra_estado(client):
    codigo = re.search(r"CR-[0-9A-F]{8}", crear_pedido(client).get_data(as_text=True)).group(0)
    r = client.get(f"/seguimiento?codigo={codigo}")
    html = r.get_data(as_text=True)
    assert "Registrado" in html and "Lima" in html

def test_cp10_codigo_inexistente_no_revela_datos(client):
    r = client.get("/seguimiento?codigo=CR-NOEXISTE")
    html = r.get_data(as_text=True)
    assert "No se encontró" in html and "Ana Pérez" not in html

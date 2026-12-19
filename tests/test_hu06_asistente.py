"""Pruebas de integración del asistente CourierBot (HU-06, HU-07, HU-08)."""
import re
from conftest import crear_pedido


def test_cp13_saludo(client):
    r = client.post("/asistente", data={"mensaje": "Hola"}, follow_redirects=True)
    html = r.get_data(as_text=True)
    assert r.status_code == 200
    assert "CourierBot" in html
    assert "estado" in html.lower() or "cotiz" in html.lower()


def test_cp14_cotizacion_por_asistente(client):
    r = client.post("/asistente", data={"mensaje": "Cotizar de Lima a Cusco 2 kg"}, follow_redirects=True)
    html = r.get_data(as_text=True)
    assert r.status_code == 200
    # Misma lógica que el módulo de cotización: 8 + 2.5*2 = 13, *1.5 = 19.50
    assert "19.50" in html or "19,50" in html


def test_cp15_estado_codigo_inexistente(client):
    r = client.post("/asistente", data={"mensaje": "Estado del pedido CR-NOEXISTE"}, follow_redirects=True)
    html = r.get_data(as_text=True)
    assert r.status_code == 200
    assert "No encontré" in html or "no encontr" in html.lower()


def test_cp16_estado_codigo_valido(client):
    codigo = re.search(r"CR-[0-9A-F]{8}", crear_pedido(client).get_data(as_text=True)).group(0)
    r = client.post("/asistente", data={"mensaje": f"Estado del pedido {codigo}"}, follow_redirects=True)
    html = r.get_data(as_text=True)
    assert r.status_code == 200
    assert codigo in html
    assert "Registrado" in html or "estado" in html.lower()


def test_cp17_horario_y_sedes(client):
    r1 = client.post("/asistente", data={"mensaje": "¿A qué hora atienden?"}, follow_redirects=True)
    assert "8:00" in r1.get_data(as_text=True) or "lunes" in r1.get_data(as_text=True).lower()
    r2 = client.post("/asistente", data={"mensaje": "Cuáles son las sedes"}, follow_redirects=True)
    html = r2.get_data(as_text=True)
    assert "Lima" in html and "Cusco" in html

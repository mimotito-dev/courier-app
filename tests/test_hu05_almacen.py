from conftest import crear_pedido
import re

def test_cp11_ingreso_actualiza_estado(client):
    codigo = re.search(r"CR-[0-9A-F]{8}", crear_pedido(client).get_data(as_text=True)).group(0)
    client.post("/almacen", data={"codigo": codigo, "estado_paquete": "Con daños",
                                  "responsable": "Marta", "observaciones": "Caja abollada"}, follow_redirects=True)
    html = client.get(f"/seguimiento?codigo={codigo}").get_data(as_text=True)
    assert "En almacén" in html

def test_cp12_ingreso_a_pedido_inexistente_rechazado(client):
    r = client.post("/almacen", data={"codigo": "CR-NADA", "estado_paquete": "Conforme",
                                      "responsable": "Marta"}, follow_redirects=True)
    assert "pedido existente" in r.get_data(as_text=True)

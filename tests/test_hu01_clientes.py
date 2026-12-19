from conftest import crear_cliente

def test_cp01_campos_obligatorios(client):
    r = client.post("/clientes", data={"nombre": "", "tipo_doc": "DNI", "nro_doc": ""}, follow_redirects=True)
    assert "obligatorios" in r.get_data(as_text=True)

def test_cp02_documento_duplicado(client):
    crear_cliente(client)
    r = crear_cliente(client)
    assert "Ya existe un cliente" in r.get_data(as_text=True)

def test_cp03_cliente_aparece_y_se_busca(client):
    crear_cliente(client)
    r = client.get("/clientes?q=Ana")
    assert "Ana Pérez" in r.get_data(as_text=True)

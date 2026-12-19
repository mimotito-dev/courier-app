from courier.cotizacion import calcular_tarifa

def test_cp04_calculo_misma_sede():
    assert calcular_tarifa("Lima", "Lima", 2) == 13.0

def test_cp05_calculo_otra_sede():
    assert calcular_tarifa("Lima", "Cusco", 2) == 19.5

def test_cp06_peso_cero_rechazado(client):
    r = client.post("/cotizar", data={"origen": "Lima", "destino": "Cusco", "peso": "0"})
    assert "mayor a cero" in r.get_data(as_text=True)

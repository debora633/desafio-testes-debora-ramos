import pytest


def test_cotacao_carreta_com_pedagio(client):
    r = client.post("/api/v1/cotacoes", json={
        "tipo_veiculo": "CARRETA",
        "distancia_km": 100,
        "peso_carga_kg": 1000,
        "carga_perigosa": False,
        "pracas_pedagio": 3,
    })
    assert r.status_code == 200
    corpo = r.json()
    # RN05: 4,90 x 100 + 260,00 = 750,00 | RN07: 7,40 x 5 eixos x 3 praças = 111,00
    assert corpo["frete_minimo"] == "750.00"
    assert corpo["pedagio"] == "111.00"
    assert corpo["valor_total"] == "861.00"


def test_cotacao_arredondamento_vuc(client):
    r = client.post("/api/v1/cotacoes", json={
        "tipo_veiculo": "VUC",
        "distancia_km": 1000.5,
        "peso_carga_kg": 1000,
        "carga_perigosa": False,
        "pracas_pedagio": 0,
    })
    assert r.status_code == 200
    corpo = r.json()
    # (2,10 x 1000,5 + 80,00) x 0,90 = 1962,945 -> 1962.95
    assert corpo["frete_minimo"] == "1962.95"
    assert corpo["pedagio"] == "0.00"
    assert corpo["valor_total"] == "1962.95"


@pytest.mark.xfail(reason="DEF-01: acréscimo de 20% de carga perigosa é aplicado sobre o frete todo, não só na distância")
def test_cotacao_carga_perigosa_so_na_distancia(client):
    r = client.post("/api/v1/cotacoes", json={
        "tipo_veiculo": "TOCO",
        "distancia_km": 1500.5,
        "peso_carga_kg": 4320,
        "carga_perigosa": True,
        "pracas_pedagio": 0,
    })
    assert r.status_code == 200
    corpo = r.json()
    # ((2,80 x 1500,5) x 1,20 + 120,00) x 0,90 = 4645,512 -> 4645.51
    assert corpo["frete_minimo"] == "4645.51"
    assert corpo["pedagio"] == "0.00"
    assert corpo["valor_total"] == "4645.51"


@pytest.mark.xfail(reason="DEF-02: desconto de 10% não é aplicado quando a distância é exatamente 1.000 km")
def test_cotacao_desconto_exatamente_1000km(client):
    r = client.post("/api/v1/cotacoes", json={
        "tipo_veiculo": "TOCO",
        "distancia_km": 1000,
        "peso_carga_kg": 1000,
        "carga_perigosa": False,
        "pracas_pedagio": 0,
    })
    assert r.status_code == 200
    corpo = r.json()
    # (2,80 x 1000 + 120,00) x 0,90 = 2628,00
    assert corpo["frete_minimo"] == "2628.00"
    assert corpo["pedagio"] == "0.00"
    assert corpo["valor_total"] == "2628.00"
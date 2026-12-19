from datetime import datetime, timezone
import pytest

from app import relogio

DATA_HOJE = "2026-12-18"
DATA_ONTEM = "2026-12-17"
DATA_90_DIAS = "2027-03-18"
DATA_91_DIAS = "2027-03-19"


@pytest.fixture(autouse=True)
def fixar_agora(monkeypatch):
    # 2026-12-18 15:00 UTC = 2026-12-18 12:00 em America/Recife
    monkeypatch.setattr(
        relogio,
        "agora_utc",
        lambda: datetime(2026, 12, 18, 15, 0, tzinfo=timezone.utc),
    )


def _viagem_valida(**ajustes):
    dados = {
        "tipo_veiculo": "TOCO",
        "distancia_km": 500,
        "peso_carga_kg": 2000,
        "carga_perigosa": False,
        "pracas_pedagio": 0,
        "placa": "ABC1D23",
        "motorista_nome": "Joao Silva",
        "motorista_cpf": "52998224725",
        "motorista_mopp": False,
        "origem": "Recife",
        "destino": "Salvador",
        "data_partida": DATA_HOJE,
    }
    dados.update(ajustes)
    return dados


# RN01: Placa

def test_placa_com_espacos_e_hifen_e_normalizada(client):
    r = client.post("/api/v1/viagens", json=_viagem_valida(placa=" ABC-1234 "))
    assert r.status_code == 201
    assert r.json()["placa"] == "ABC1234"


@pytest.mark.xfail(reason="DEF-04: placa com letras minúsculas é rejeitada na validação")
def test_placa_minuscula_e_aceita_e_normalizada(client):
    r = client.post("/api/v1/viagens", json=_viagem_valida(placa="abc1234"))
    assert r.status_code == 201
    assert r.json()["placa"] == "ABC1234"


def test_placa_invalida(client):
    r = client.post("/api/v1/viagens", json=_viagem_valida(placa="1234567"))
    assert r.status_code == 422
    assert any(e["campo"] == "placa" for e in r.json()["erros"])


# --- RN02: CPF ---

def test_cpf_com_mascara_e_normalizado(client):
    r = client.post("/api/v1/viagens", json=_viagem_valida(motorista_cpf="529.982.247-25"))
    assert r.status_code == 201
    assert r.json()["motorista_cpf"] == "52998224725"


@pytest.mark.xfail(reason="DEF-05: API aceita CPF com 11 dígitos iguais")
@pytest.mark.parametrize("cpf", ["11111111111", "111.111.111-11"])
def test_cpf_digitos_iguais_invalido(client, cpf):
    r = client.post("/api/v1/viagens", json=_viagem_valida(motorista_cpf=cpf))
    assert r.status_code == 422
    assert any(e["campo"] == "motorista_cpf" for e in r.json()["erros"])


def test_cpf_digito_verificador_invalido(client):
    r = client.post("/api/v1/viagens", json=_viagem_valida(motorista_cpf="52998224724"))
    assert r.status_code == 422
    assert any(e["campo"] == "motorista_cpf" for e in r.json()["erros"])


# --- RN08: Data de partida ---

def test_data_partida_hoje_e_aceita(client):
    r = client.post("/api/v1/viagens", json=_viagem_valida(data_partida=DATA_HOJE))
    assert r.status_code == 201


@pytest.mark.xfail(reason="DEF-06: API rejeita data exatamente a 90 dias de hoje")
def test_data_partida_90_dias_e_aceita(client):
    r = client.post("/api/v1/viagens", json=_viagem_valida(
        motorista_cpf="13607241414",
        data_partida=DATA_90_DIAS,
    ))
    assert r.status_code == 201


@pytest.mark.parametrize("data", [DATA_ONTEM, DATA_91_DIAS])
def test_data_partida_fora_do_limite(client, data):
    r = client.post("/api/v1/viagens", json=_viagem_valida(data_partida=data))
    assert r.status_code == 422
    assert any(e["campo"] == "data_partida" for e in r.json()["erros"])


@pytest.mark.parametrize("data", [DATA_ONTEM, DATA_91_DIAS])
def test_data_partida_fora_do_limite(client, data):
    r = client.post("/api/v1/viagens", json=_viagem_valida(data_partida=data))
    assert r.status_code == 422
    assert any(e["campo"] == "data_partida" for e in r.json()["erros"])


# RN11 e RN10: Carga perigosa e conflito de motorista 

def test_carga_perigosa_sem_mopp_retorna_422(client):
    r = client.post("/api/v1/viagens", json=_viagem_valida(
        carga_perigosa=True,
        motorista_mopp=False,
    ))
    assert r.status_code == 422


def test_conflito_motorista_mesma_data_retorna_409(client):
    r1 = client.post("/api/v1/viagens", json=_viagem_valida())
    assert r1.status_code == 201

    r2 = client.post("/api/v1/viagens", json=_viagem_valida(motorista_cpf="529.982.247-25"))
    assert r2.status_code == 409


def test_rn11_verificada_antes_da_rn10(client):
    r1 = client.post("/api/v1/viagens", json=_viagem_valida())
    assert r1.status_code == 201

    r2 = client.post("/api/v1/viagens", json=_viagem_valida(
        carga_perigosa=True,
        motorista_mopp=False,
    ))
    assert r2.status_code == 422


# RN09: Ciclo de vida

def test_transicoes_validas_agendada_em_transito_entregue(client):
    criada = client.post("/api/v1/viagens", json=_viagem_valida())
    assert criada.status_code == 201
    vid = criada.json()["id"]

    r1 = client.patch(f"/api/v1/viagens/{vid}/status", json={"status": "EM_TRANSITO"})
    assert r1.status_code == 200
    assert r1.json()["status"] == "EM_TRANSITO"

    r2 = client.patch(f"/api/v1/viagens/{vid}/status", json={"status": "ENTREGUE"})
    assert r2.status_code == 200
    assert r2.json()["status"] == "ENTREGUE"


def test_transicoes_invalidas_retornam_409(client):
    criada = client.post("/api/v1/viagens", json=_viagem_valida())
    assert criada.status_code == 201
    vid = criada.json()["id"]

    assert client.patch(f"/api/v1/viagens/{vid}/status", json={"status": "AGENDADA"}).status_code == 409
    assert client.patch(f"/api/v1/viagens/{vid}/status", json={"status": "ENTREGUE"}).status_code == 409


@pytest.mark.xfail(reason="DEF-03: API permite cancelar viagem que já está EM_TRANSITO")
def test_cancelar_viagem_em_transito_retorna_409(client):
    criada = client.post("/api/v1/viagens", json=_viagem_valida())
    assert criada.status_code == 201
    vid = criada.json()["id"]

    assert client.patch(f"/api/v1/viagens/{vid}/status", json={"status": "EM_TRANSITO"}).status_code == 200

    r = client.patch(f"/api/v1/viagens/{vid}/status", json={"status": "CANCELADA"})
    assert r.status_code == 409
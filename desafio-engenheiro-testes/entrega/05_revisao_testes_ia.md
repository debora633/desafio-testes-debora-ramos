# Revisão de Testes Gerados por IA — T6

**Arquivo analisado:** `revisao_ia/test_gerado_por_ia.py` 
**Execução atual:** `pytest revisao_ia -v` — 8 passed

## Veredito geral

Não aprovar como está. O fato de os 8 testes passarem na versão 1.3.0 dá uma falsa sensação de segurança, disfarçando defeitos reais já reproduzidos e documentados (`DEF-01` e `DEF-03`).

## Problemas globais

- **Isolamento:** `client = TestClient(app)` é criado no escopo do módulo sem limpar o estado em memória entre os testes (sem fixture de reset).
- **Determinismo:** `VIAGEM_BASE` usa `date.today() + timedelta(days=10)` em tempo de importação, em vez de fixar o relógio da aplicação com `monkeypatch` em `app.relogio.agora_utc`.

---

## Revisão teste a teste

### 1. `test_frete_carreta_carga_perigosa`
- **Decisão:** Mudar
- **Problemas:**
  - **Oráculo incorreto (mascara `DEF-01`):** espera `"900.00"` apenas espelhando o comportamento atual com defeito. O acréscimo de carga perigosa está sendo aplicado sobre o frete inteiro, e não apenas sobre a parcela de distância (RN06/RF01).
- **Correção / Cobertura na T4:** já substituído na suíte principal por `tests/test_cotacoes.py::test_cotacao_carga_perigosa_so_na_distancia`, marcado com `@pytest.mark.xfail(reason="DEF-01: ...")` validando o valor calculado pela especificação.

---

### 2. `test_criar_viagem`
- **Decisão:** Mudar
- **Problemas:**
  - **Asserção fraca / oráculo inválido:** `assert r.status_code in (200, 201, 422)` aceita até erro de validação (`422`) para uma entrada válida.
  - **Determinismo:** depende de `date.today()` em vez de `monkeypatch` em `app.relogio.agora_utc`.
  - **Asserção incompleta:** não verifica `id` nem `status` inicial no corpo da resposta.
- **Como deveria ficar:**

```python
def test_criar_viagem(client, monkeypatch):
    monkeypatch.setattr("app.relogio.agora_utc", lambda: datetime(2026, 12, 18, 15, 0, tzinfo=timezone.utc))
    payload = {**VIAGEM_BASE, "data_partida": "2026-12-28"}
    r = client.post("/api/v1/viagens", json=payload)
    assert r.status_code == 201
    corpo = r.json()
    assert corpo["id"]
    assert corpo["status"] == "AGENDADA"
```

---

### 3. `test_listar_viagens_retorna_a_viagem_criada`
- **Decisão:** Mudar
- **Problemas:**
  - **Isolamento:** depende da execução prévia de `test_criar_viagem` para que `total_itens == 1`. Se rodar isolado ou em outra ordem, falha.
  - **Asserção incompleta:** valida apenas a contagem (`total_itens == 1`), sem conferir se o item retornado é o mesmo que foi criado.
- **Como deveria ficar:**

```python
def test_listar_viagens_retorna_a_viagem_criada(client, monkeypatch):
    monkeypatch.setattr("app.relogio.agora_utc", lambda: datetime(2026, 12, 18, 15, 0, tzinfo=timezone.utc))
    criada = client.post("/api/v1/viagens", json={**VIAGEM_BASE, "data_partida": "2026-12-28"}).json()

    r = client.get("/api/v1/viagens")
    assert r.status_code == 200
    dados = r.json()
    assert dados["total_itens"] == 1
    assert dados["itens"][0]["id"] == criada["id"]
```

---

### 4. `test_cancelar_viagem_em_transito`
- **Decisão:** Mudar
- **Problemas:**
  - **Oráculo incorreto (mascara `DEF-03`):** valida que cancelar uma viagem `EM_TRANSITO` retorna `200` e `"CANCELADA"`, quando a especificação (RN09/RF05) proíbe essa transição (`409`).
  - **Pré-condições não verificadas:** não valida o status do `POST` inicial nem do `PATCH` para `EM_TRANSITO`.
- **Como deveria ficar:**

```python
@pytest.mark.xfail(reason="DEF-03: API permite cancelar viagem EM_TRANSITO")
def test_cancelar_viagem_em_transito_retorna_409(client, monkeypatch):
    monkeypatch.setattr("app.relogio.agora_utc", lambda: datetime(2026, 12, 18, 15, 0, tzinfo=timezone.utc))
    criacao = client.post("/api/v1/viagens", json={**VIAGEM_BASE, "motorista_cpf": "111.444.777-35", "data_partida": "2026-12-28"})
    assert criacao.status_code == 201
    viagem_id = criacao.json()["id"]

    inicio = client.patch(f"/api/v1/viagens/{viagem_id}/status", json={"status": "EM_TRANSITO"})
    assert inicio.status_code == 200

    r = client.patch(f"/api/v1/viagens/{viagem_id}/status", json={"status": "CANCELADA"})
    assert r.status_code == 409
```

---

### 5. `test_placas_validas`
- **Decisão:** Remover 
- **Problemas:**
  - **Endpoint errado:** envia requisição para `POST /api/v1/cotacoes`, que nem aceita o campo `placa` (a variável do loop sequer é usada no JSON).
  - **Asserção engolida:** usa `try ... except AssertionError: pass`, fazendo o teste passar sempre.
  - **Dado inválido misturado:** `"AB12345"` não é uma placa válida.
  - **Sem parametrização:** loop manual impede identificar qual placa falhou individualmente.
- **Como deveria ficar:**

```python
@pytest.mark.parametrize("placa", ["ABC1234", "ABC1D23"])
def test_placas_validas_sao_aceitas(client, monkeypatch, placa):
    monkeypatch.setattr("app.relogio.agora_utc", lambda: datetime(2026, 12, 18, 15, 0, tzinfo=timezone.utc))
    r = client.post("/api/v1/viagens", json={**VIAGEM_BASE, "placa": placa, "data_partida": "2026-12-28"})
    assert r.status_code == 201
```

---

### 6. `test_cpf_valido_e_aceito`
- **Decisão:** Mudar
- **Problemas:**
  - **Mock indevido:** usa `patch("app.regras.cpf_valido", return_value=True)` para forçar um CPF inválido (`"123.456.789-00"`) a passar, testando o mock em vez da validação real.
  - **Asserção frouxa:** `assert r.status_code != 422 or "motorista_cpf" not in str(r.json())` aceitaria até erro `500`.
- **Como deveria ficar:**

```python
def test_cpf_valido_e_aceito(client, monkeypatch):
    monkeypatch.setattr("app.relogio.agora_utc", lambda: datetime(2026, 12, 18, 15, 0, tzinfo=timezone.utc))
    r = client.post("/api/v1/viagens", json={**VIAGEM_BASE, "motorista_cpf": "529.982.247-25", "data_partida": "2026-12-28"})
    assert r.status_code == 201
```

---

### 7. `test_peso_maximo_carreta`
- **Decisão:** Mudar
- **Problemas:**
  - **Determinismo:** `data_partida` está fixa em `"2026-12-20"` sem fixar o relógio da API. Passa hoje (18/12/2026), mas a partir de 21/12/2026 continuará retornando `422` pelo motivo errado (data no passado).
  - **Asserção incompleta:** não verifica se o erro `422` foi especificamente no campo `peso_carga_kg`.
- **Como deveria ficar:**

```python
def test_peso_acima_maximo_carreta_retorna_422(client, monkeypatch):
    monkeypatch.setattr("app.relogio.agora_utc", lambda: datetime(2026, 12, 18, 15, 0, tzinfo=timezone.utc))
    r = client.post("/api/v1/viagens", json={
        **VIAGEM_BASE,
        "peso_carga_kg": 33001,
        "motorista_cpf": "390.533.447-05",
        "data_partida": "2026-12-20",
    })
    assert r.status_code == 422
    assert any(e["campo"] == "peso_carga_kg" for e in r.json()["erros"])
```

---

### 8. `test_tipo_veiculo_invalido`
- **Decisão:** Aceitar 
- **Análise:** teste isolado, no endpoint correto e com asserção clara tanto no status HTTP (`422`) quanto no campo com erro (`tipo_veiculo`).
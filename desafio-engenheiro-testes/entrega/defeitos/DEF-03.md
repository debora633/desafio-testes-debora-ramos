## DEF-03 — API permite cancelar viagem que já está EM_TRANSITO

| Campo | Valor |
|---|---|
| Regra violada | RN09 / RF05 |
| Severidade | Alta |
| Prioridade | Alta |
| Versão | 1.3.0 |
| Teste que detecta | `tests/test_viagens.py::test_cancelar_viagem_em_transito_retorna_409` |

**Pré-condições**
Existir uma viagem com status `EM_TRANSITO` (no teste, a viagem de `id: 2`, criada como `AGENDADA` e avançada para `EM_TRANSITO`).

**Passos para reproduzir**
```bash
# 1. Criar a viagem (id 2)
curl -X 'POST' \
  'http://127.0.0.1:8000/api/v1/viagens' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "tipo_veiculo": "TOCO",
  "distancia_km": 500,
  "peso_carga_kg": 2000,
  "carga_perigosa": true,
  "pracas_pedagio": 0,
  "placa": "ABC1D23",
  "motorista_nome": "Maria Silva",
  "motorista_cpf": "13607241414",
  "motorista_mopp": true,
  "origem": "Recife",
  "destino": "Salvador",
  "data_partida": "2026-12-18"
}'

# 2. Mudar status para EM_TRANSITO
curl -X 'PATCH' \
  'http://127.0.0.1:8000/api/v1/viagens/2/status' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "status": "EM_TRANSITO"
}'

# 3. Tentar cancelar a viagem já EM_TRANSITO
curl -X 'PATCH' \
  'http://127.0.0.1:8000/api/v1/viagens/2/status' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "status": "CANCELADA"
}'
```

**Resultado esperado** (com o cálculo ou trecho da especificação)
Pela RN09, só viagens AGENDADA podem ser canceladas e qualquer outra transição é rejeitada com 409. Então a tentativa de EM_TRANSITO → CANCELADA deveria retornar 409 e manter o status EM_TRANSITO.

**Resultado obtido**
A API retornou 200 e alterou o status da viagem para "CANCELADA".

**Evidência** (saída, log ou captura)
![alt text](image-2.png)

**Justificativa da severidade e da prioridade**
Severidade e prioridade altas porque quebra a regra de ciclo de vida da viagem (RN09), permitindo cancelar uma viagem já em andamento e até liberar indevidamente o motorista para outro agendamento na mesma data.

**Causa provável** (opcional: arquivo e linha)
Não verificado no código.
## DEF-06 — API rejeita data de partida exatamente a 90 dias de hoje

| Campo | Valor |
|---|---|
| Regra violada | RN08 / RF02 |
| Severidade | Média |
| Prioridade | Média |
| Versão | 1.3.0 |
| Teste que detecta | `tests/test_viagens.py::test_data_partida_90_dias_e_aceita` |

**Pré-condições**
API disponível (reproduzido via TestClient com app.relogio.agora_utc fixado em 2026-12-18 15:00 UTC, equivalente a 2026-12-18 12:00 em America/Recife). Também reproduzido manualmente no Swagger em 2026-12-18 à noite (quando o relógio UTC da API já estava em 2026-12-19).

**Passos para reproduzir**
Enviar um `POST /api/v1/viagens` válido com `data_partida` igual a `"2027-03-18"` (exatamente 90 dias após `2026-12-18`: 12 dias em dez + 31 em jan + 28 em fev + 19 em mar = 90).

```bash
curl -X 'POST' \
  'http://127.0.0.1:8000/api/v1/viagens' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "tipo_veiculo": "TOCO",
  "distancia_km": 500,
  "peso_carga_kg": 2000,
  "carga_perigosa": false,
  "pracas_pedagio": 0,
  "placa": "ABC1D23",
  "motorista_nome": "Gustavo Silva",
  "motorista_cpf": "658.873.080-28",
  "motorista_mopp": false,
  "origem": "Recife",
  "destino": "Salvador",
  "data_partida": "2027-03-19"
}'
```

**Resultado esperado** (com o cálculo ou trecho da especificação)
Pela RN08, a data de partida não pode ser anterior a hoje e deve estar a no máximo 90 dias de hoje, inclusive. Logo, "2027-03-19" deveria ser aceita com 201 Created.

**Resultado obtido**
A API retornou 422.

**Evidência** (saída, log ou captura)
![alt text](image-5.png)

**Justificativa da severidade e da prioridade**
Severidade e prioridade médias porque impede o agendamento no último dia válido permitido pela regra (erro típico de limite < 90 em vez de <= 90), embora não bloqueie o fluxo principal para datas mais próximas.

**Causa provável** (opcional: arquivo e linha)
Não verificado no código.
## DEF-05 — API aceita CPF com todos os 11 dígitos iguais

| Campo | Valor |
|---|---|
| Regra violada | RN02 / RF02 |
| Severidade | Média |
| Prioridade | Média |
| Versão | 1.3.0 |
| Teste que detecta | `tests/test_viagens.py::test_cpf_digitos_iguais_invalido` |

**Pré-condições**
API disponível (reproduzido via `TestClient` com o repositório limpo). Não precisa de dados prévios.

**Passos para reproduzir**
Enviar um `POST /api/v1/viagens` válido, trocando apenas `motorista_cpf` por `"11111111111"` ou `"111.111.111-11"`.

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
  "motorista_nome": "Joao Silva",
  "motorista_cpf": "11111111111",
  "motorista_mopp": false,
  "origem": "Recife",
  "destino": "Salvador",
  "data_partida": "2026-12-18"
}'
```

**Resultado esperado** (com o cálculo ou trecho da especificação)
Pela RN02, CPFs com os 11 dígitos iguais (como 111.111.111-11) são inválidos e devem ser rejeitados com 422 Unprocessable Entity, retornando erro no campo motorista_cpf.

**Resultado obtido**
A API retornou 201 Created tanto para "11111111111" quanto para "111.111.111-11".

**Evidência** (saída, log ou captura)
![alt text](image-4.png)

**Justificativa da severidade e da prioridade**
Severidade e prioridade médias porque permite cadastrar viagens com CPFs inválidos (sequências repetidas passam no cálculo matemático dos dígitos verificadores, mas são explicitamente proibidas pela RN02), comprometendo a integridade dos dados e o controle de conflito de motorista.

**Causa provável** (opcional: arquivo e linha)
Não verificado no código.
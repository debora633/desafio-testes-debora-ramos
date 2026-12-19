## DEF-04 — Placa com letras minúsculas é rejeitada na validação

| Campo | Valor |
|---|---|
| Regra violada | RN01 / RF02 |
| Severidade | Média |
| Prioridade | Média |
| Versão | 1.3.0 |
| Teste que detecta | `tests/test_viagens.py::test_placa_minuscula_e_aceita_e_normalizada` |

**Pré-condições**
API rodando localmente em `http://127.0.0.1:8000`. Não precisa de dados prévios.

**Passos para reproduzir**
```bash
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
  "placa": "abc-1234",
  "motorista_nome": "Lucy Silva",
  "motorista_cpf": "102.065.410-40",
  "motorista_mopp": true,
  "origem": "Recife",
  "destino": "Salvador",
  "data_partida": "2026-12-18"
}'
```

**Resultado esperado** (com o cálculo ou trecho da especificação)
Pela RN01, antes de validar, o sistema remove espaços nas pontas, converte as letras para maiúsculas e remove o hífen. Assim, "abc-1234" deveria ser normalizada para "ABC1234" e aceita com 201 Created.

**Resultado obtido**
A API remove espaços nas pontas e hífen corretamente, mas rejeita placas com letras minúsculas (como "abc1234" e " abc-1234 ") com 422 ("Placa inválida"), sem converter para maiúsculas antes de validar.

**Evidência** (saída, log ou captura)
![alt text](image-3.png)

**Justificativa da severidade e da prioridade**
Severidade e prioridade médias porque impede o cadastro de viagens válidas quando a placa vem formatada pelo usuário (com hífen, letras minúsculas ou espaços extras), embora exista contorno enviando já normalizada.

**Causa provável** (opcional: arquivo e linha)
Não verificado no código.
## DEF-02 — Desconto de 10% não é aplicado quando a distância é exatamente 1.000 km

| Campo | Valor |
|---|---|
| Regra violada | RN06 / RF01 |
| Severidade | Alta |
| Prioridade | Alta |
| Versão | 1.3.0 |
| Teste que detecta | `tests/test_cotacoes.py::test_cotacao_desconto_exatamente_1000km` |

**Pré-condições**
API rodando localmente em `http://127.0.0.1:8000`. Não precisa de dados prévios.

**Passos para reproduzir**
```bash
curl -X 'POST' \
  'http://127.0.0.1:8000/api/v1/cotacoes' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "tipo_veiculo": "TOCO",
  "distancia_km": 1000,
  "peso_carga_kg": 1000,
  "carga_perigosa": false,
  "pracas_pedagio": 0
}'
```

**Resultado esperado** (com o cálculo ou trecho da especificação)
Pela RN06 "4. Viagens a partir de 1.000 km recebem desconto de 10% sobre o frete."

1. Componente de distância (TOCO, R$ 2,80/km): 2,80 × 1000 = 2800,00
2. carga e descarga: 2800,00 + 120,00 = 2920,00
3. Desconto de 10% (1000 >= 1000): 2920,00 × 0,90 = 2628,00
4. Esperado: frete_minimo: "2628.00", pedagio: "0.00", valor_total: "2628.00".

**Resultado obtido**
A API retornou frete_minimo: "2920.00" e valor_total: "2920.00", sem aplicar o desconto de 10%.

**Evidência** (saída, log ou captura)
![alt text](image-1.png)

**Justificativa da severidade e da prioridade**
Severidade e prioridade altas porque cobra 10% a mais exatamente no limite da regra (1.000 km), impactando o valor financeiro da cotação e da viagem.

**Causa provável** (opcional: arquivo e linha)
Não verificado no código.
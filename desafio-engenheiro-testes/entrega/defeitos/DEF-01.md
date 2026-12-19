## DEF-01 — Acréscimo de carga perigosa é aplicado sobre o frete todo, não só na distância

| Campo | Valor |
|---|---|
| Regra violada | RN06 / RF01 |
| Severidade | Alta |
| Prioridade | Alta |
| Versão | 1.3.0 |
| Teste que detecta | `tests/test_cotacoes.py::test_cotacao_carga_perigosa_so_na_distancia` |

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
  "distancia_km": 1500.5,
  "peso_carga_kg": 4320,
  "carga_perigosa": true,
  "pracas_pedagio": 0
}'
```

**Resultado esperado** (com o cálculo ou trecho da especificação)
Pela RN06: "2. Carga perigosa: acréscimo de 20% sobre o componente de distância."

1. Componente de distância (TOCO, R$ 2,80/km): 2,80 × 1500,5 = 4201,40
2. Carga perigosa (+20% só na distância): 4201,40 × 1,20 = 5041,68
3. carga e descarga: 5041,68 + 120,00 = 5161,68
4. Desconto de 10% (>= 1.000 km): 5161,68 × 0,90 = 4645,512
5. Arredondado: frete_minimo: "4645.51", pedagio: "0.00", valor_total: "4645.51".

**Resultado obtido** 
A API retornou frete_minimo: "4667.11" e valor_total: "4667.11". Esse valor bate com aplicar os 20% em cima do frete já somado com carga e descarga.

**Evidência** (saída, log ou captura)
![alt text](image.png)

**Justificativa da severidade e da prioridade**
Severidade e prioridade altas porque afeta diretamente o cálculo de preço de qualquer cotação ou viagem com carga perigosa, gerando cobrança a mais para o cliente.

**Causa provável** (opcional: arquivo e linha)
Não verificado no código.
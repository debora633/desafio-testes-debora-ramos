## 1. Objetivo e escopo
Testar a API RotaCerta v1.3 para ver se ela segue as regras da especificação (`RF01–RF06` e `RN01–RN11`) e achar bugs reais dentro do tempo do desafio.

### 1.1 Dentro do escopo
- Rotas da API: cotação (`POST /api/v1/cotacoes`), agendamento (`POST /api/v1/viagens`), consulta (`GET /api/v1/viagens/{id}`), listagem com filtros e paginação (`GET /api/v1/viagens`), alteração de status (`PATCH /api/v1/viagens/{id}/status`), `GET /health` e `POST /api/v1/_teste/reset`.
- Regras de negócio `RN01–RN11`: placa, CPF, capacidade por tipo de veículo, distância, cálculo de frete/pedágio e arredondamento, data de partida no fuso `America/Recife`, transições de status, conflito de motorista e carga perigosa com MOPP.
- Respostas de erro `404`, `409` e `422` no formato padrão `{"erros": [{"campo": ..., "mensagem": ...}]}`.
- Formatação de dinheiro (string com duas casas decimais) e datas (`AAAA-MM-DD`).

### 1.2 Fora do escopo (e por quê)
- Teste de carga/performance: não dá tempo nas 10h e o sistema guarda tudo em memória.
- Autenticação e segurança: a especificação não tem login nem controle por usuário/empresa.
- Frontend: o desafio é só a API.
- Persistência depois de reiniciar o servidor: os dados ficam em memória de propósito.

## 2. Análise de riscos
| Risco | Probabilidade | Impacto | Prioridade | Como será tratado |
|---|---|---|---|---|
| Conta errada no frete, pedágio ou arredondamento (`RN06`, `RN07`) | Alta | Alto | Alta (P1) | Testar os cálculos na mão e automatizar casos com carga perigosa, desconto de 10% (>= 1.000 km) e arredondamento `0,005 -> 0,01`. |

| Deixar passar carga perigosa sem MOPP ou motorista com duas viagens no mesmo dia (`RN10`, `RN11`) | Média | Alto | Alta (P1) | Testar as combinações possíveis de `carga_perigosa` x `motorista_mopp` e checar se o `422` acontece antes do `409`. |

| Permitir transição de status proibida (`RN09`) | Média | Alto | Alta (P1) | Testar todas as trocas de status válidas e inválidas, incluindo repetir o mesmo status e mexer em viagem já entregue/cancelada. |

| Bug na validação ou normalização de placa e CPF (`RN01`, `RN02`) | Alta | Médio | Média (P2) | Testar placa antiga, Mercosul, com hífen, minúsculas, espaços, CPF com dígitos iguais e dígito verificador inválido. |

| Erro na data de partida por causa do fuso `America/Recife` (`RN08`) | Média | Médio | Média (P2) | Testar limites (ontem, hoje, +90 dias, +91 dias) usando data dinâmica no fuso certo. |

| Paginação, filtros e ordenação errados (`RF04`) | Média | Baixo | Baixa (P3) | Testar empate de data, filtro por placa com máscara, página vazia e limites de `pagina`/`tamanho`. |

| Problema em `/health` ou `/_teste/reset` (`RF06`) | Baixa | Baixo | Baixa (P3) | Checagem rápida pra garantir que o servidor responde e limpa os dados. |

## 3. Abordagem
- Níveis e tipos de teste: testes de API, olhando só para o que a especificação pede. Foco em testes funcionais (fluxo normal e erro) e conferência do formato das respostas JSON e códigos HTTP.

- Técnicas de projeto de casos
    - Partição de equivalência: separar entradas válidas e inválidas (placa, CPF, tipo de veículo e status).
    - Análise de valor-limite: testar as bordas dos campos numéricos, de texto e de data (distância, peso, pedágios, nome do motorista, data de partida e paginação).
    - Tabela de decisão: testar combinações entre regras, como carga perigosa com e sem MOPP.
    - Transição de estados: testar as mudanças de status permitidas e proibidas na viagem.

- Testes manuais e exploratórios × automatizados
    - Vou começar testando manualmente no Swagger/curl porque é mais rápido para achar bug logo e registrar na T5.
    - Depois, vou automatizar em pytest os casos principais e os bugs que eu confirmar nos testes manuais.

## 4. Ambiente e dados de teste
- Rodar localmente em Python com `.venv`.
- Swagger (`/docs`) e `curl` para os testes manuais; `pytest` + `TestClient` para os automatizados.
- Usar `POST /api/v1/_teste/reset` antes dos testes para um não atrapalhar o outro.
- Usar CPFs e placas fictícios válidos/inválidos e calcular datas sempre a partir de hoje (`America/Recife`) usando `app/relogio.py` nos testes automatizados.

## 5. Critérios de entrada, de saída e de suspensão
- Entrada: `.venv` funcionando, dependências instaladas, API respondendo no `/health` (pros testes manuais) e análise da especificação (T1) feita.
- Saída: prioridades P1 e P2 testadas, bugs que eu achar reproduzidos e anotados na T5 com evidência, e os testes automatizados que eu escrever rodando sem erro inesperado.
- Suspensão: servidor não subir, erro 500 direto nas rotas principais ou `/api/v1/_teste/reset` parar de limpar os dados.

## 6. Cronograma (dentro das 10 horas) e métricas de acompanhamento
Já foram umas 3h entre ambiente, T1 e fechando este plano. Nas ~7h que sobram, vou fazer na ordem que dá mais resultado primeiro:

| Etapa | Tempo estimado | O que vou fazer |
|---|---|---|
| Ambiente, T1 e T2 | ~3h | Feitas |
| Testes manuais + T5 (bugs) | ~2h | Testar as rotas (P1 -> P3) e já ir anotando os bugs reais |
| T4 (automação `pytest`) | ~2h | Passar os bugs achados (`xfail`) e os casos principais pro `pytest` |
| T6 (revisão de testes de IA) | ~45 min | Revisar o `revisao_ia/test_gerado_por_ia.py` |
| T3 (casos de teste) | ~1h | Montar os casos com as técnicas e a matriz de rastreabilidade |
| T8 (relatório final e uso de IA) | ~30 min | Resumir o que testei, riscos e se recomendo liberar a v1.3 |
| T7 (CI no GitHub Actions) | ~45 min | Fazer o `.github/workflows/testes.yml` e atualizar o README (se der tempo) |

**Como vou acompanhar:**
- Quantas regras (`RF01–RF06` e `RN01–RN11`) já foram testadas.
- Quantos bugs confirmados anotei na T5 (por prioridade: P1, P2 e P3).
- No `pytest`: quantos testes estão passando, marcados com `xfail` ou falhando.
- Quanto tempo ainda tenho dentro das 7h restantes.
| ID | Trecho / regra | Problema (ambiguidade, lacuna ou inconsistência) | Pergunta ao time | Premissa adotada | Testes afetados |
|---|---|---|---|---|---|
| AMB-01 | RF01 - Resposta 200| Lacuna: o campo 'peso_carga_kg' não aparece como campo na resposta **200**| A ausência do campo 'peso_carga_kg' foi intencional ou deveria retornar? | Adotado que foi intencional e que a resposta 200 só deve conter os campos listados(sem 'peso_carga_kg') | Teste de conferir os campos da resposta 200 |

| AMB-02 | RF02 - origem e destino| Lacuna - não fala se a comparação entre origem e destino ignora acentos e remove espaços nas pontas | Ao comparar origem e destino vai ignorar acentos e remover espaços na postas? | Ignorar apenas maiúsculas e minúsculas e desconsiderar espaços nas pontas | Teste de validação de origem e destino iguais |

| AMB-03 | RF02 - 'c'riada_em' | Lacuna: não especifica se 'criada_em' inclui hora ou apenas a data | O campo 'criada_em'deve conter apenas a data ou também a hora? | adotado validar apenas que o campo irá tratar da data | Teste de conferir os campos e formato da resposta 201 |

| AMB-04 | RN01 - Placa com hífen | Ambiguidade: diz que antes de validar "remove o hífen" e logo depois diz que "o formato antigo pode ser informado com hífen". Não fica claro se a placa com hífen é aceita ou não | Uma placa enviada com hífen deve ser aceita e normalizada ou não? | Adotado que a placa enviada com hífen será aceita e normalizada antes de validar | Teste de validação e normalização de placa |

| AMB-05 | RN02 - Pontuação no CPF | Ambiguidade: diz que o CPF é aceito com ou sem pontuação, mas não deixa claro se só aceita a pontuação padrão(xxx.xxx.xxx-xx) ou se também aceita se a pontuação tiver fora do lugar padrão| O sistema deve rejeitar CPFs com pontuação fora do padrão ou apenas vai extrair os dígitos? | Adotado que o sistema vai apenas extrair os dígitos | teste de validação de formato de CPF |

| AMB- 06 | RN04 - 'tipo_veiculo' | Lacuna: a tabela lista os tipos de veiculs em maiúsculo, porém não fala se serão aceitos em minúsculo também | O campo 'tipo_veiculo' diferencia maiúsculas e minúsculas? | Adotado que o sistema exige que sejam em maiúsculas | Teste de veículos em minúsculo |

| AMB-07 | RF04 - Listagem(página e total de páginas) | Lacuna: não informa o que acontece quando o usuário pede uma página maior que 'total_paginas' | Pedir uma página a mais que o 'total_paginas' deve retornar 200 com lista vazia ou um erro? | Adotado retornar 200 com lista vazia | teste de paginação fora do limite |

| AMB-08 | RF04 - Filtro por placa inválida | Lacuna: diz que a placa no filtro é normalizada como em RN01, mas não fala se uma placa fora do formato válido gera erro ou apenas retorna uma lista vazia | Filtrar por placa inválida deve retornar erro ou lista vazia? | Adotado retornar uma lista vazia | teste de filtro por placa inválida |

| AMB-09 | RF06 - `POST /api/v1/_teste/reset` | Lacuna: diz que apaga todas as viagens, mas não informa se o id da viagem também volta para 1 | Após resetar, a próxima viagem criada deverá vir com id=1?| Adotado não assumir que o id volta para 1 após o reset | Testes de criação e consulta de viagens após reset |
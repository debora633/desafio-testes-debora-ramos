# Declaração de uso de IA

| Ferramenta (e modelo) | Tarefas em que usei | Como usei |
|---|---|---|
| Gemini | T4, T5, T6, T7, T8 | Usei mais como apoio pra agilizar o que era repetitivo: tirar dúvidas pontuais de `pytest`, formatar os registros de defeitos, montar o esqueleto do GitHub Actions e do `README.md`, revisar o texto da T6 e organizar o relatório final. |

## Principais pedidos (prompts)

1. Pedir um rascunho inicial do workflow do GitHub Actions (`.github/workflows/testes.yml`) e do `README.md` com os comandos pra rodar os testes localmente (T7).
2. Revisar a escrita e organizar os problemas que eu apontei em `revisao_ia/test_gerado_por_ia.py` (T6).
3. Encaixar o relatório final e esta declaração nos modelos de `docs/templates/` (T8).

## O que conferi, corrigi ou descartei

- Os defeitos (`DEF-01` a `DEF-06`), as severidades e os resultados esperados foram todos levantados e confirmados por mim, lendo a especificação e rodando o `pytest`.
- Rodei `pytest revisao_ia -v` na minha máquina pra ver o que acontecia de fato em cada um dos 8 testes antes de fechar a T6.
- Cortei um monte de coisa extra que a IA colocou no `README.md` e deixei só como rodar a suíte localmente, que era o que a T7 pedia.
- Ajustei os caminhos pro meu ambiente no Windows (`desafio-engenheiro-testes/`) e rodei a cobertura real (`87%`) pra colocar no relatório.

## Reflexão: onde a IA ajudou e onde atrapalhou

Ajudou bem a ganhar tempo nas partes mais mecânicas, tipo montar o YAML do CI, formatar tabela e dar uma limpada no texto. O problema é que ela tende a escrever demais e se não revisar, pode passar bugs, como ficou na T6, acabou escrevendo testes que passam só porque copiaram o comportamento com bug da API.
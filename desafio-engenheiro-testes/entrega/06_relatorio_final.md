# Relatório de testes — RotaCerta v1.3

**Para:** gerente de produto · **Data:** 18/12/2026 · **Autor(a):** Débora Ramos

## Resumo (3 a 5 linhas)

Testei os fluxos principais da API RotaCerta v1.3 (cotação de frete, criação/listagem de viagens e mudança de status), revisei os testes gerados por IA (`revisao_ia/`) e configurei os testes automáticos no GitHub Actions. Encontrei e registrei **6 defeitos reais (`DEF-01` a `DEF-06`)**, todos já cobertos por testes marcados com `xfail`. Os problemas mais sérios afetam o cálculo do frete para carga perigosa (`DEF-01`) e o cancelamento de viagens em andamento (`DEF-03`). Minha recomendação é não liberar a versão 1.3** antes de corrigir esses pontos.

## O que foi testado e como

- **Cotações (`POST /api/v1/cotacoes`):** testes automáticos com `pytest` e `TestClient` conferindo cálculo base, tipos de veículo, faixas de peso e adicional de carga perigosa.
- **Viagens (`POST /api/v1/viagens` e `GET /api/v1/viagens`):** criação, validação de campos (CPF, placa, peso máximo e data de partida com relógio fixado via `monkeypatch`) e listagem.
- **Status (`PATCH /api/v1/viagens/{id}/status`):** teste das mudanças de status permitidas e das que devem ser bloqueadas.
- **Testes gerados por IA (`revisao_ia/test_gerado_por_ia.py`):** revisão manual dos 8 testes para checar se o resultado esperado, o isolamento, as datas e as verificações estavam certos.
- **Automação no GitHub:** workflow `.github/workflows/testes.yml` rodando `pytest` e gerando cobertura do pacote `app` a cada push.

## Defeitos encontrados por severidade

| Severidade | Quantidade | IDs |
|---|---|---|
| Crítica | 0 | — |
| Alta | 3 | DEF-01, DEF-02, DEF-03 |
| Média | 3 | DEF-04, DEF-05, DEF-06 |
| Baixa | 0 | — |

## Cobertura alcançada e o que ficou sem teste

- **Cobertura do pacote `app`:** 87% no total (222 linhas, 28 não cobertas), com 100% em `calculo.py`, `config.py`, `modelos.py` e `repositorio.py`, 95% em `validacoes.py`, 83% em `regras.py`, 74% em `main.py` e 67% em `relogio.py`.
- **O que ficou sem teste:** testes de carga/performance, concorrência, segurança/autenticação (fora do escopo da especificação) e alguns cenários de borda que não deu tempo de automatizar.

## Riscos remanescentes

- **Cálculo errado (`DEF-01`):** o adicional de carga perigosa está sendo aplicado no frete inteiro, o que gera valores diferentes da regra (RN06).
- **Cancelamento indevido (`DEF-03`):** a API deixa cancelar uma viagem que já está `EM_TRANSITO`, o que bagunça o controle das entregas.
- **Dados inválidos (`DEF-04` e demais):** falhas de validação podem deixar passar informações fora do padrão no sistema.

## Recomendação sobre a liberação

Não liberar a versão 1.3 agora. Os defeitos `DEF-01` (preço de frete errado) e `DEF-03` (cancelar viagem em trânsito) mexem direto em regras importantes do sistema. O ideal é corrigir pelo menos os defeitos críticos e altos, rodar os testes de novo no GitHub Actions (que vai avisar automaticamente quais `xfail` passaram) e só depois liberar.
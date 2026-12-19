# Desafio de Engenharia de Testes — RotaCerta API

## Como executar a suíte de testes localmente

A suíte utiliza `pytest` com `TestClient` do FastAPI e não precisa do servidor rodando.

### Windows (PowerShell)

```powershell
cd desafio-engenheiro-testes
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest -v
```

### Linux / macOS

```bash
cd desafio-engenheiro-testes
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest -v
```

### Cobertura

```bash
pytest --cov=app --cov-report=term-missing
```

Os testes de defeitos conhecidos (`DEF-01` a `DEF-06`) estão marcados com `@pytest.mark.xfail` (`xfail_strict = true` no `pytest.ini`), então a suíte finaliza sem falhas na versão atual (`passed` + `xfailed`).
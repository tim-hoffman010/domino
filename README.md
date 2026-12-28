# Domino

A Python workspace for OpenAI experiments in JupyterLab or VS Code.

## Get started

Install [uv](https://docs.astral.sh/uv/) and run these commands from the repository root.

```sh
uv sync --locked
cp .env.example .env
uv run jupyter lab
```

Before making API calls, set `OPENAI_API_KEY` in your local `.env`. Git ignores that file. In VS Code, select the Python interpreter in `.venv` as the notebook kernel.

## Try a notebook cell

```python
from domino.utils import calculate

assert calculate(2, 3) == 5
```

Once your key is configured, initialize the client from a notebook in the repository root.

```python
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(".env")
client = OpenAI()
```

## Dependencies

The project supports Python 3.12 or later. Use `uv add` for runtime packages and `uv add --dev` for notebook tools. Commit both `pyproject.toml` and `uv.lock` after changes.

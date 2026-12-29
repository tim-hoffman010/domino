# Domino

Enter an event to explore its market effects. If you include a proposed market outcome, Domino automatically tests that hypothesis. Compare how causal chains differ across regimes.

## Run locally

Use Python 3.12+, uv, and Node.js 22.16+ with npm. From the repository root run

```sh
uv sync --locked
npm --prefix domino/ui ci
npm --prefix domino/ui run build
uv run python -m domino.ui
```

Open [Domino](http://127.0.0.1:8765). To run analyses, set `OPENAI_API_KEY` in the repository's ignored `.env` file and restart the server. The app generates examples in one paid request per day while the server is running. Each submitted analysis makes additional paid requests.

See [UI development](domino/ui/README.md) for browser builds and tests.

## Use in Python

Select the project's Python environment or run `uv run jupyter lab`. With an API key configured, try

```python
from domino import get_event, get_market, discover_regimes

event = get_event("The Strait of Hormuz reopens")
market = get_market(event)
if market.instruments:
    print(discover_regimes(event, market))
```

Run `uv run python -m unittest discover -s tests` to test the local API without calling OpenAI.

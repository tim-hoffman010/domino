import json

from domino.interface.llm import Regimes, query
from domino.reasoning.prompts import ANALYST_ROLE, REGIME_DISCOVERY


def discover_regimes(event, market):
    if not market.instruments:
        raise ValueError("Regime discovery requires at least one instrument.")

    payload = {
        "event": event.model_dump(exclude={"id"}),
        "market": market.model_dump(),
    }
    developer = f"{ANALYST_ROLE}\n\n{REGIME_DISCOVERY}"
    return query(json.dumps(payload), developer, Regimes)

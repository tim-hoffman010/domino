import json

from domino.interface.llm import Events, Regimes, query
from domino.reasoning.prompts import ANALYST_ROLE, CHAIN_BUILDING, REGIME_DISCOVERY


def discover_regimes(event, market):
    if not market.instruments:
        raise ValueError("Regime discovery requires at least one instrument.")

    payload = {
        "event": event.model_dump(),
        "market": market.model_dump(),
    }
    developer = f"{ANALYST_ROLE}\n\n{REGIME_DISCOVERY}"
    return query(json.dumps(payload), developer, Regimes)


def build_chain(event, outcome, regime):
    """Return the full causal sequence, or None if the outcome is unlikely."""
    payload = {
        "event": event.model_dump(),
        "outcome": outcome.model_dump(),
        "regime": regime.model_dump(),
    }
    developer = f"{ANALYST_ROLE}\n\n{CHAIN_BUILDING}"
    result = query(json.dumps(payload), developer, Events)
    if not result.events:
        return None
    if len(result.events) < 2:
        raise ValueError("A causal chain must include both endpoints.")
    return result



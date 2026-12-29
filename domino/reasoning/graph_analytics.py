import json

from domino.interface import llm
from domino.interface.data_structures import Events, Regimes
from domino.interface.llm import query
from . import prompts


def discover_regimes(event, market, investor_profile=None):
    if not market.instruments:
        raise ValueError("Regime discovery requires at least one instrument.")

    payload = {
        "event": event.model_dump(),
        "investor_profile": investor_profile or llm.INVESTOR_PROFILE,
        "market": market.model_dump(),
    }
    developer = f"{prompts.ANALYST_ROLE}\n\n{prompts.REGIME_DISCOVERY}"
    return query(json.dumps(payload), developer, Regimes)


def build_chain(event, outcome, regime, investor_profile=None):
    """Return the full causal sequence, or None if the outcome is unlikely."""
    payload = {
        "event": event.model_dump(),
        "investor_profile": investor_profile or llm.INVESTOR_PROFILE,
        "outcome": outcome.model_dump(),
        "regime": regime.model_dump(),
    }
    developer = f"{prompts.ANALYST_ROLE}\n\n{prompts.CHAIN_BUILDING}"
    result = query(json.dumps(payload), developer, Events)
    if not result.events:
        return None
    if len(result.events) < 2:
        raise ValueError("A causal chain must include both endpoints.")
    return result



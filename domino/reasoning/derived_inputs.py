import json

from domino.interface import llm
from domino.interface.data_structures import Event, Events, Market
from domino.interface.llm import query
from domino.reasoning.prompts import (
    ANALYST_ROLE,
    MARKET_DISCOVERY,
    MARKET_GUIDELINES,
    MARKET_VALIDATION,
    market_outcomes_prompt,
)


def get_market(event, effect=None, investor_profile=None):
    payload = {
        "event": event.model_dump(),
        "investor_profile": investor_profile or llm.INVESTOR_PROFILE,
    }
    if effect is None:
        task = MARKET_DISCOVERY
    else:
        payload["effect"] = effect.model_dump()
        task = MARKET_VALIDATION

    developer = f"{ANALYST_ROLE}\n\n{task}\n\n{MARKET_GUIDELINES}"
    market = query(json.dumps(payload), developer, Market)
    if effect is not None and len(market.instruments) > 1:
        raise ValueError("Validation requires at most one instrument.")
    return market


def get_market_outcomes(market: Market, hypothesis: Event | None = None) -> Events:
    """Generate distinct scenarios, each covering the entire market."""
    names = list(dict.fromkeys(i.name for i in market.instruments))

    if not names:
        return Events(events=[])
    max_outcomes = 3 ** len(names)
    payload = {"instruments": names}
    if hypothesis is not None:
        payload["hypothesis"] = hypothesis.model_dump()

    developer = market_outcomes_prompt(max_outcomes)
    outcomes = query(json.dumps(payload), developer, Events)
    # Limit downstream model calls even if the response exceeds the requested count.
    return Events(events=outcomes.events[:max_outcomes])

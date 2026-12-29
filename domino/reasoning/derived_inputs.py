import json

from pydantic import Field

from domino.interface import llm
from domino.interface.llm import Event, Events, Instrument, Market, query
from domino.reasoning.prompts import ANALYST_ROLE, MARKET_GUIDELINES


class _ValidationMarket(Market):
    instruments: list[Instrument] = Field(max_length=1)


def get_market(event, effect=None):
    payload = {
        "event": event.model_dump(),
        "investor_profile": llm.INVESTOR_PROFILE,
    }
    if effect is None:
        schema = Market
        task = "Select up to two material exposures to the event. Return fewer when appropriate."
    else:
        payload["effect"] = effect.model_dump()
        schema = _ValidationMarket
        task = """Select at most one instrument matching the effect's exact metric.
        Choose the best eligible benchmark without listing alternatives.
        Return an empty list if no credible match exists. For a curve or spread,
        preserve the relationship between its legs. Prefer a futures calendar
        spread for curve slope when eligible. Never substitute an outright
        price tracker for a spread. Preserve specified maturities and use
        relative tenors if unspecified."""

    developer = f"{ANALYST_ROLE}\n\n{task}\n\n{MARKET_GUIDELINES}"
    return query(json.dumps(payload), developer, schema)


def get_market_outcomes(market: Market, hypothesis: Event | None = None) -> Events:
    """Generate distinct scenarios, each covering the entire market."""
    names = list(dict.fromkeys(i.name for i in market.instruments))

    max_outcomes = 3 ** len(names)
    payload = {"instruments": names}
    if hypothesis is not None:
        payload["hypothesis"] = hypothesis.model_dump()

    developer = f"""{ANALYST_ROLE}
        Generate the smallest set of scenarios covering materially distinct
        outcomes for the whole market. Merge minor variations. Return at most
        {max_outcomes} scenarios. Do not aim to fill the limit.
        Give each scenario a concise title and describe every instrument's
        behavior over the same horizon in brief, free-form language.
        Include every instrument name verbatim in each description. Avoid
        causal explanations and probability estimates.
        If a hypothesis is supplied, reflect it in the first complete scenario
        and explore meaningful alternatives in the others."""
    outcomes = query(json.dumps(payload), developer, Events)
    return outcomes

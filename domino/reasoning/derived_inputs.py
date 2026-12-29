import json

from domino.interface import llm
from domino.interface.llm import Event, Events, Market, query
from domino.reasoning.prompts import ANALYST_ROLE, EVENT_FORMAT, MARKET_GUIDELINES


def get_market(event, effect=None):
    payload = {
        "event": event.model_dump(exclude={"id"}),
        "investor_profile": llm.INVESTOR_PROFILE,
    }
    if effect is None:
        task = """Identify material exposures to the initiating event.
        Return zero to three instruments without filling a quota."""
    else:
        payload["effect"] = effect.model_dump(exclude={"id"})
        task = """Match the exact metric in the effect. For an outright price,
        choose one direct eligible product per target. For a curve or spread,
        preserve the relationship between its legs. Prefer a futures calendar
        spread for curve slope when eligible. Never substitute an outright
        price tracker for a spread. Preserve specified maturities and use
        relative tenors if unspecified. Omit targets without a credible match."""

    developer = f"{ANALYST_ROLE}\n\n{task}\n\n{MARKET_GUIDELINES}"
    return query(json.dumps(payload), developer, Market)


def get_market_outcomes(market, hypothesis=None):
    if not market.instruments:
        raise ValueError("Outcome generation requires at least one instrument.")

    payload = {"market": market.model_dump()}
    if hypothesis is not None:
        payload["hypothesis"] = hypothesis.model_dump(exclude={"id"})

    developer = f"""{ANALYST_ROLE}
        Enumerate possible outcomes for each supplied instrument. Use a common
        metric, baseline and horizon within each instrument. Include its name
        in every outcome. Cover distinct possibilities such as increases,
        decreases and little change where applicable.
        If a hypothesis is supplied, it already covers one possibility.
        Return only complementary alternatives for that instrument, respecting
        its thresholds. Do not repeat or paraphrase the hypothesis.
        Do not predict likelihoods, infer causes or build causal chains.
        {EVENT_FORMAT}"""
    outcomes = query(json.dumps(payload), developer, Events)
    if hypothesis is None:
        return outcomes
    alternatives = [e for e in outcomes.events if e.id != hypothesis.id]
    return Events(events=[hypothesis, *alternatives])

from .interface.data_structures import Regime
from .interface.llm import query
from .reasoning import get_market, get_market_outcomes, discover_regimes, build_chain


def detect_mode(text: str) -> str:
    """Classify the input without running either analysis."""
    prompt = """Classify a market scenario. Output only validation or discovery.
    validation = an initiating event AND a proposed financial result.
    A statement counts, including clauses joined by a comma, "and" or "but".
    No explicit causal claim is needed. Ignore whether the result seems likely.
    discovery = only an event, or an open question without a proposed result.
    "Rates are cut but stocks fall" -> validation
    "Rates are cut, what happens to stocks?" -> discovery"""
    mode = query(text, prompt, model="gpt-4.1-mini").strip().lower()
    if mode not in ("discovery", "validation"):
        raise ValueError("Could not classify the request. Try rephrasing the scenario.")
    return mode


def build_chains(event, effect=None, investor_profile=None):
    """Group plausible chains by regime, flagging an implausible hypothesis first."""
    market = get_market(event, effect, investor_profile=investor_profile)
    if not market.instruments:
        return {}
    outcomes = get_market_outcomes(market, hypothesis=effect)
    regimes = discover_regimes(event, market, investor_profile=investor_profile).regimes
    # No meaningful contrasts still leaves the original event to evaluate.
    if not regimes:
        regimes = [Regime(
            name="Event as stated",
            description="No distinct regimes were identified. Only the stated conditions are assumed.",
        )]

    results = {}
    for regime in regimes:
        chains = []
        for index, outcome in enumerate(outcomes.events):
            chain = build_chain(event, outcome, regime, investor_profile=investor_profile)
            if chain is not None:
                chains.append(chain)
            elif effect is not None and index == 0:
                # The first scenario represents the supplied hypothesis.
                chains.append("Not plausible")
        results[regime] = chains
    return results

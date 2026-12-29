from .reasoning import get_market, get_market_outcomes, discover_regimes, build_chain


# get_market(event, effect)
# identify relevant tradable instruments, respecting the investor profile

# get_market_outcomes(market)
# generate distinct scenarios, each covering every instrument in the market

# discover_regimes(event, market)
# identify macroeconomic or geopolitical context that
# may influence market outcomes, assuming the event holds

# build_chain(event, outcome, regime)
# if there is a plausible sequence of events that can lead
# from initation to outcome return them, else None. Context/regime aware


def build_chains(event, effect=None):
    """Group plausible chains by regime, flagging an implausible hypothesis first."""
    market = get_market(event, effect)
    outcomes = get_market_outcomes(market, hypothesis=effect)
    regimes = discover_regimes(event, market)

    results = {}
    for regime in regimes.regimes:
        chains = []
        for index, outcome in enumerate(outcomes.events):
            chain = build_chain(event, outcome, regime)
            if chain is not None:
                chains.append(chain)
            elif effect is not None and index == 0:
                # The first scenario represents the supplied hypothesis.
                chains.append("Not plausible")
        results[regime] = chains
    return results

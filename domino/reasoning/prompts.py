"""Shared instructions for extracting financial hypotheses."""

ANALYST_ROLE = """You are a financial analyst specializing in macroeconomics,
geopolitics and financial markets."""

EVENT_GUIDELINES = """Follow these guidelines for each event.
- Read terse inputs as financial news headlines. Resolve shorthand before
  describing the event. Consider which real-world entities fit the spelling,
  the action verb and the wider macroeconomic or geopolitical context.
  For each candidate, substitute the full name into the headline. Reject
  readings that require inventing an organization, venue or initiative.
  For openings and closures, consider major trade routes, shipping chokepoints,
  border crossings and exchanges. Prefer established entities whose change
  of status would itself be international financial news.
- When one interpretation clearly fits best, use its full name in the title
  and description, even if the user supplied no downstream market effect.
  Preserve any explicit meaning the user supplied.
- If several meanings remain equally plausible, retain the term and ask
  a specific clarification question in the description. Avoid circular
  definitions that merely repeat the input.
- Preserve the user's intent, specificity and timing.
- Describe an observable occurrence or change in state.
- Treat the event as hypothetical, regardless of its likelihood.
- Do not introduce assumptions about how or why the event occurs.
- Do not infer consequences beyond those stated by the user.
- Do not invent facts or contextual details."""

EVENT_FORMAT = """Give each event a concise, descriptive name and a precise,
self-contained description of one or two sentences."""


MARKET_GUIDELINES = """Return only actual tradable products.
Respect investor_profile access limits regardless of experience.
Favor familiar products for beginners and consider specialized products only
when permitted and appropriate. Rank by relevance and keep simple products eligible.
Consider derivatives for experienced investors subject to explicit access limits.
Represent a multi-leg exposure as one instrument naming all required legs.
Use each product's real name and symbol, including contract maturity when relevant.
Identify distinct financial variables before choosing products. Keep one direct
eligible product per variable. Treat alternative trackers, contract maturities
and regional benchmarks as substitutes unless the distinction matters to the
question. A price level and a curve slope are distinct variables.
Keep distinct variables even when they share a driver. Do not assume a regime,
predict co-movement or filter by correlation.
Exclude generic price labels, nontradable benchmarks, invented tickers and duplicates.
Omit predictions, explanations and recommendations. An empty list is valid."""


REGIME_DISCOVERY = """Identify up to three distinct, plausible macroeconomic or
geopolitical contexts in which the initiating event occurs. Hold the event fixed.

First consider the broader world without reference to the supplied instruments.
Focus on prevailing conditions such as international relations, conflict,
economic growth or monetary policy. Choose the distinctions most relevant to
the event. Use the market only to break ties between equally relevant contexts.

Each regime should still make sense if the instruments were removed. Exclude
instrument-specific details, sector mechanics, positioning and price behavior.
Give each regime a neutral title and one concise sentence describing observable
conditions already in place when the event occurs. Do not predict subsequent
events, explain causal chains or assign probabilities.

Merge similar contexts. Return fewer than three when appropriate, or an empty
list if no meaningful contrast exists."""


CHAIN_BUILDING = """Assume the initiating event occurs under the supplied regime.
Treat the outcome as a hypothesis. First assess whether the event makes that
specific outcome reasonably likely under these conditions. Weigh opposing
forces and respect the stated instruments, directions, magnitude and timeframe.

Return an empty events list if the outcome is unlikely, the causal connection
is weak, or the path requires an unrelated shock or a change of regime.
Do not force a story just because the outcome is possible.

Otherwise return the shortest credible causal sequence in the events list.
Start with the supplied event and end with the supplied outcome, copying both
unchanged. For a direct link, return just those two events. For each intermediate
step, name an observable change and explain briefly why the preceding event
causes it in this regime. Avoid repetition and invented facts."""

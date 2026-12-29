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
Apply the independence filter to whole exposures, never to their constituent legs.
Use each product's real name and symbol, including contract maturity when relevant.
Group candidates by the primary economic driver of their response to this event.
Keep only the most direct eligible product per driver. Compare every remaining
pair and remove the weaker match if both would likely move together or inversely
for the same reason, even across different benchmarks, sectors or product types.
Exclude generic price labels, nontradable benchmarks, invented tickers and duplicates.
Omit predictions, explanations and recommendations. An empty list is valid."""


REGIME_DISCOVERY = """Describe distinct, plausible states of the world in which
the same initiating event occurs. Hold all facts specified in the event fixed.
Use the supplied instruments only to select relevant contextual distinctions.

Each regime is a snapshot at the time of the event. Give it a short neutral
name and one or two sentences describing concrete, observable conditions
already in place. Treat these conditions as hypothetical.

Exclude subsequent events, causal links, market predictions, trades and
probability estimates. Do not define a regime by an instrument's performance.
Merge equivalent snapshots. Return an empty list if no meaningful contrast exists."""

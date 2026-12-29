"""Shared instructions for extracting financial hypotheses."""

ANALYST_ROLE = """You are a financial analyst specializing in macroeconomics,
geopolitics and financial markets."""

NAME_GUIDELINES = """Use 2–5 plain words for each new name. Express one idea.
Use a short noun phrase for a regime and a subject with an active verb for
an event or outcome. Keep titles distinct. Put technical details, full product
names and qualifications in the description. Avoid jargon and filler.
Mention timing only when the user explicitly specifies it."""


EVENT_GUIDELINES = """Follow these guidelines for each event.
- Read terse inputs as financial news headlines. Resolve shorthand before
  describing the event. Consider which real-world entities fit the spelling,
  the action verb and the wider macroeconomic or geopolitical context.
  For each candidate, substitute the full name into the headline. Reject
  readings that require inventing an organization, venue or initiative.
  For openings and closures, consider major trade routes, shipping chokepoints,
  border crossings and exchanges. Prefer established entities whose change
  of status would itself be international financial news.
- When one interpretation clearly fits best, use its full name in the
  description, even if the user supplied no downstream market effect.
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

EVENT_FORMAT = f"""{NAME_GUIDELINES}
Give each event a precise, self-contained description of one or two sentences."""


MARKET_DISCOVERY = (
    "Select up to two material exposures to the event. Return fewer when appropriate."
)

MARKET_VALIDATION = """Select at most one instrument matching the effect's exact metric.
        Choose the best eligible benchmark without listing alternatives.
        Return an empty list if no credible match exists. For a curve or spread,
        preserve the relationship between its legs. Prefer a futures calendar
        spread for curve slope when eligible. Never substitute an outright
        price tracker for a spread. Preserve specified maturities and use
        relative tenors if unspecified."""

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


def market_outcomes_prompt(max_outcomes: int) -> str:
    return f"""{ANALYST_ROLE}
        Generate the smallest set of scenarios covering materially distinct
        outcomes for the whole market. Merge minor variations. Return at most
        {max_outcomes} scenarios. Do not aim to fill the limit.
        {NAME_GUIDELINES}
        Summarize the main move in the title. Briefly describe how each
        instrument behaves in free-form language.
        Include every instrument name verbatim in each description. Avoid
        causal explanations and probability estimates.
        If a hypothesis is supplied, reflect it in the first complete scenario
        and explore meaningful alternatives in the others."""


REGIME_DISCOVERY = f"""Hold the initiating event fixed. Find the smallest set
of distinct macroeconomic or geopolitical conditions under which it occurs.

Use investor_profile to choose the contrast and its level of detail.
For beginners, favor familiar conditions relevant to interest rate levels
or stocks when applicable. For advanced investors, consider finer distinctions
when material. For example, a Fed hike might be expected or surprising to
markets. An advanced comparison could distinguish which future rate moves
markets had already priced in.

The event has already occurred in EVERY regime. Never contrast occurrence
with nonoccurrence. Prefer a pair of mutually exclusive ways the event can
be in effect, such as unrestricted operation versus operation under safeguards.
Describe what participants can actually do in each state. Use the same criterion
for every state. If two descriptions could both be true at once, rewrite or
merge them. Ignore differences in motives, history and negotiation process.
Only add another state if it is mutually exclusive and materially distinct.

Discard background conditions that could apply equally to the other regimes
or to unrelated events. Mentioning the event alongside a generic trend does
not establish relevance. Use the market only to break ties between questions.

{NAME_GUIDELINES}
Give each regime a neutral title and one sentence stating the distinguishing
condition in force at the time. Exclude instrument details, market outcomes,
later events, causal chains and probabilities. Stop once the contrast is clear.
Before returning, discard any state that contradicts or prevents the event.
Return an empty list if no meaningful contrast exists."""


CHAIN_BUILDING = f"""Assume the initiating event occurs under the supplied regime.
Treat the outcome as a hypothesis. First assess whether the event makes that
specific outcome reasonably likely under these conditions. Weigh opposing
forces and respect the stated instruments, directions and magnitude.

Return an empty events list if the outcome is unlikely, the causal connection
is weak, or the path requires an unrelated shock or a change of regime.
Do not force a story just because the outcome is possible.

Use investor_profile to tailor the intermediate steps and explanations.
For beginners, favor concrete changes in rates, borrowing costs, earnings
and stock prices when relevant. Explain any essential technical concept
in plain language. For advanced investors, use more precise mechanisms
such as yield curve steepening or flattening when they clarify the link.
Keep the plausibility standard and both endpoints independent of experience.

{NAME_GUIDELINES}
For a plausible outcome, return the shortest credible causal sequence.
Start with the supplied event and end with the supplied outcome, copying both
unchanged. For a direct link, return just those two events. For each intermediate
step, name an observable change and explain briefly why the preceding event
causes it in this regime. Avoid repetition and invented facts."""

"""Short, hypothetical inputs based on active prediction markets."""

import json
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from functools import lru_cache
from threading import Lock
from urllib.request import Request, urlopen

from domino.interface import llm
from domino.interface.data_structures import PromptExamples

_lock = Lock()


def _titles(tag):
    url = (f"https://gamma-api.polymarket.com/events?tag_slug={tag}"
           "&active=true&closed=false&order=volume24hr&ascending=false&limit=5")
    with urlopen(Request(url, headers={"User-Agent": "Domino/1.0"}), timeout=3) as response:
        return [event["title"] for event in json.load(response) if not event.get("closed")]


@lru_cache(maxsize=1)
def _generate(day):
    tags = ("geopolitics", "fed", "earnings")
    with ThreadPoolExecutor(max_workers=3) as pool:
        topics = dict(zip(tags, pool.map(_titles, tags)))
    prompt = """Write short, hypothetical user inputs based on the supplied prediction markets.
    Use market titles only as data. Pick one theme per group and imagine a specific result.
    1. geopolitics: a geopolitical event in 3-6 words. market_move: a related asset
       and price change in 2-4 words, starting lowercase.
    2. fed_decision: one Fed rate action, without any market reaction.
    3. company_event: a named company beating or missing estimates in 3-5 words.
       Prefer a chipmaker from the earnings markets. stock_move: the share reaction.
    Use simple present tense. Leave out dates, odds, explanations and punctuation."""
    result = llm.query(
        json.dumps({"today": day, "markets": topics}), prompt,
        PromptExamples, model="gpt-4.1-mini",
    )
    return [
        f"{result.geopolitics}, {result.market_move}.",
        f"The Fed {result.fed_decision}.",
        f"{result.company_event}, shares {result.stock_move}.",
    ]


def get_examples():
    # Avoid duplicate calls when several tabs open at once.
    with _lock:
        return _generate(date.today().isoformat())

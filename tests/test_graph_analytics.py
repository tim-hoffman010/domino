import json
import unittest
from unittest.mock import patch

from domino.interface import Event, Events, Instrument, Market, Regime, Regimes, llm
from domino.reasoning import graph_analytics


class InvestorProfileTests(unittest.TestCase):
    def test_regimes_and_chains_read_current_profile(self):
        event = Event(name="Fed hikes rates", description="The Fed raises its policy rate.")
        outcome = Event(name="Stocks fall", description="The S&P 500 declines.")
        market = Market(instruments=[Instrument(name="SPY")])
        regime = Regime(name="Surprise hike", description="Investors expected no change.")
        for profile in ("Beginner, stocks only", "Advanced, familiar with bond futures"):
            with (
                self.subTest(profile=profile),
                patch.object(llm, "INVESTOR_PROFILE", profile),
                patch.object(graph_analytics, "query", side_effect=[
                    Regimes(regimes=[regime]), Events(events=[event, outcome])
                ]) as query,
            ):
                graph_analytics.discover_regimes(event, market)
                graph_analytics.build_chain(event, outcome, regime)
                self.assertEqual(query.call_count, 2)
                for call in query.call_args_list:
                    payload, prompt, _ = call.args
                    self.assertEqual(json.loads(payload)["investor_profile"], profile)
                    self.assertIn("investor_profile", prompt)

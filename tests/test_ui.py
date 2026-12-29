import json
import unittest
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from threading import Thread
from unittest.mock import patch

from domino.interface.data_structures import Event, Events, Instrument, Market, Regime, Regimes
from domino.ui import examples, server
from domino.interface.data_structures import PromptExamples


class AppTests(unittest.TestCase):
    def setUp(self):
        self.event = Event(name="Opening", description="A route opens.")
        self.effect = Event(name="Lower costs", description="Freight costs fall.")
        self.regime = Regime(name="Agreement", description="Transit is unrestricted.")
        self.market = Market(instruments=[Instrument(name="Freight")])

    def test_auto_mode_routes_with_one_classifier_call(self):
        with (
            patch("domino.utils.query", side_effect=[" validation\n", "discovery"]) as classifier,
            patch.object(server, "get_cause_effect", return_value=Events(events=[self.event, self.effect])),
            patch.object(server, "get_event", return_value=self.event),
            patch.object(server, "build_chains", return_value={self.regime: ["Not plausible"]}) as chains,
        ):
            data = server.analyze("The Strait of Hormuz reopens, but oil prices rise.")
            self.assertEqual(data["hypothesis"], self.effect.model_dump())
            self.assertTrue(data["regimes"][0]["rejected"])
            chains.assert_called_once_with(self.event, self.effect, investor_profile=None)
            self.assertEqual(classifier.call_count, 1)
            data = server.analyze("A route opens")
            self.assertIsNone(data["hypothesis"])
            chains.assert_called_with(self.event, None, investor_profile=None)
            self.assertEqual(classifier.call_count, 2)

    def test_profile_reaches_all_three_prompts_without_changing_default(self):
        profile = "Beginner with access to ETFs only"
        with (
            patch.object(server, "detect_mode", return_value="discovery"),
            patch.object(server, "get_event", return_value=self.event),
            patch.object(server.llm, "INVESTOR_PROFILE", "Advanced investor"),
            patch("domino.reasoning.derived_inputs.query", return_value=self.market) as market,
            patch("domino.utils.get_market_outcomes", return_value=Events(events=[self.effect])),
            patch("domino.reasoning.graph_analytics.query", side_effect=[
                Regimes(regimes=[self.regime]), Events(events=[self.event, self.effect]),
            ]) as graph,
        ):
            server.analyze("A route opens", investor_profile=profile)
            self.assertEqual(graph.call_count, 2)
            for call in [market.call_args, *graph.call_args_list]:
                self.assertEqual(json.loads(call.args[0])["investor_profile"], profile)
            self.assertEqual(server.llm.INVESTOR_PROFILE, "Advanced investor")

    def test_validation_keeps_hypothesis_and_alternatives(self):
        alternative = Event(name="Higher costs", description="Freight costs rise.")
        result = Events(events=[self.event, alternative])
        with (
            patch.object(server, "detect_mode", return_value="validation"),
            patch.object(server, "get_cause_effect", return_value=Events(events=[self.event, self.effect])),
            patch("domino.utils.get_market", return_value=self.market),
            patch("domino.utils.get_market_outcomes", return_value=Events(events=[self.effect, alternative])),
            patch("domino.utils.discover_regimes", return_value=Regimes(regimes=[self.regime])),
            patch("domino.utils.build_chain", side_effect=[None, result]),
        ):
            data = server.analyze("example")
        self.assertEqual(data["hypothesis"], self.effect.model_dump())
        self.assertTrue(data["regimes"][0]["rejected"])
        self.assertEqual(data["regimes"][0]["paths"], [result.model_dump()["events"]])

    def test_no_regimes_still_tests_amd_hypothesis(self):
        event = Event(name="Jensen Huang fired", description="Nvidia dismisses Jensen Huang.")
        effect = Event(name="AMD rallies", description="AMD shares rise.")
        with (
            patch.object(server, "detect_mode", return_value="validation"),
            patch.object(server, "get_cause_effect", return_value=Events(events=[event, effect])),
            patch("domino.utils.get_market", return_value=Market(instruments=[Instrument(name="AMD")])),
            patch("domino.utils.get_market_outcomes", return_value=Events(events=[effect])),
            patch("domino.utils.discover_regimes", return_value=Regimes(regimes=[])),
            patch("domino.utils.build_chain", return_value=None) as build,
        ):
            data = server.analyze("Jensen is fired, amd rallies")
            build.assert_called_once()
            self.assertEqual(build.call_args.args[:2], (event, effect))
            self.assertTrue(data["regimes"][0]["rejected"])
            self.assertEqual(data["regimes"][0]["name"], "Event as stated")
            build.return_value = Events(events=[event, effect])
            data = server.analyze("Jensen is fired, amd rallies")
            self.assertEqual(data["regimes"][0]["paths"], [[event.model_dump(), effect.model_dump()]])

    def test_empty_market_skips_further_queries(self):
        with (
            patch.object(server, "detect_mode", return_value="discovery"),
            patch.object(server, "get_event", return_value=self.event),
            patch("domino.utils.get_market", return_value=Market(instruments=[])),
            patch("domino.utils.get_market_outcomes") as outcomes,
        ):
            self.assertEqual(server.analyze("example")["regimes"], [])
            outcomes.assert_not_called()

    def test_outcome_limit_before_chain_calls(self):
        from domino.reasoning.derived_inputs import get_market_outcomes
        with patch("domino.reasoning.derived_inputs.query", return_value=Events(events=[self.effect]*10)):
            self.assertEqual(len(get_market_outcomes(self.market).events), 3)

    def test_examples_use_one_call_for_three_inputs(self):
        examples._generate.cache_clear()
        self.addCleanup(examples._generate.cache_clear)
        result = PromptExamples(
            geopolitics="A trade deal passes", market_move="oil falls",
            fed_decision="cuts interest rates",
            company_event="AMD beats estimates", stock_move="rise",
        )
        with (
            patch.object(examples, "_titles", side_effect=lambda tag: [tag]),
            patch.object(server.llm, "query", return_value=result) as query,
        ):
            lines = examples.get_examples()
            self.assertEqual(lines, [
                "A trade deal passes, oil falls.",
                "The Fed cuts interest rates.",
                "AMD beats estimates, shares rise.",
            ])
            self.assertEqual(examples.get_examples(), lines)
            query.assert_called_once()
            self.assertEqual(set(json.loads(query.call_args.args[0])["markets"]),
                             {"geopolitics", "fed", "earnings"})

    def test_hosted_api_requires_matching_https_origin(self):
        from api.analyze import handler

        with ThreadingHTTPServer(("127.0.0.1", 0), handler) as http:
            thread = Thread(target=http.serve_forever, daemon=True)
            thread.start()
            try:
                client = HTTPConnection("127.0.0.1", http.server_port, timeout=3)
                with (
                    patch.object(server.llm, "CLIENT", object()),
                    patch.object(server, "analyze", return_value={"regimes": []}) as analyze,
                ):
                    for origin, expected in [
                        ("https://example.org", 403),
                        ("http://domino.example", 403),
                        ("https://domino.example", 200),
                    ]:
                        client.request(
                            "POST", "/api/analyze",
                            json.dumps({"text": "Test", "investor_profile": "Beginner"}),
                            {"Host": "domino.example", "Origin": origin,
                             "Content-Type": "application/json"},
                        )
                        response = client.getresponse()
                        response.read()
                        self.assertEqual(response.status, expected)
                    analyze.assert_called_once_with("Test", "Beginner")
            finally:
                http.shutdown()
                thread.join()

    def test_local_api(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), server.Handler) as http:
            thread = Thread(target=http.serve_forever, daemon=True)
            thread.start()
            try:
                client = HTTPConnection("127.0.0.1", http.server_port, timeout=3)
                origin = f"http://127.0.0.1:{http.server_port}"

                def post(text, source=origin, path="/api/analyze", **extra):
                    client.request("POST", path,
                                   json.dumps({"text": text, **extra}),
                                   {"Origin": source, "Content-Type": "application/json"})
                    response = client.getresponse()
                    return response.status, json.loads(response.read())

                with patch.object(server, "get_examples", return_value=["a", "b", "c"]) as load:
                    self.assertEqual(post("", "https://example.org", "/api/examples")[0], 403)
                    with patch.object(server.llm, "CLIENT", None):
                        self.assertEqual(post("", path="/api/examples"), (200, []))
                    load.assert_not_called()
                    with patch.object(server.llm, "CLIENT", object()):
                        self.assertEqual(post("", path="/api/examples"), (200, ["a", "b", "c"]))
                        load.side_effect = TimeoutError
                        self.assertEqual(post("", path="/api/examples"), (200, []))

                with patch.object(server, "analyze", return_value={"regimes": []}) as analyze:
                    self.assertEqual(post("test", "https://example.org")[0], 403)
                    self.assertEqual(post("  ")[0], 400)
                    with patch.object(server.llm, "CLIENT", None):
                        self.assertEqual(post("test")[0], 503)
                    analyze.assert_not_called()
                    with patch.object(server.llm, "CLIENT", object()):
                        self.assertEqual(post("test"), (200, {"regimes": []}))
                        analyze.assert_called_once_with("test", server.llm.INVESTOR_PROFILE)
                        self.assertEqual(post("test", investor_profile="  ")[0], 400)
                        self.assertEqual(post("test", investor_profile=42)[0], 400)
                        self.assertEqual(post("test", investor_profile=" Stocks only ")[0], 200)
                        analyze.assert_called_with("test", "Stocks only")
            finally:
                http.shutdown()
                thread.join()

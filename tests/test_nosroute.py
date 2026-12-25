import json, pathlib, sys, unittest
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "src"))
from nosroute.core import Workload, estimate_cost_usd, parse_markets, route
from nosroute.templates import TEMPLATE_KINDS, build_job_definition, validate_job_definition
from nosroute.mcp_server import call_tool, handle

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW = json.loads((ROOT / "evidence/markets-snapshot.json").read_text())
MARKETS = parse_markets(RAW)

class TestMarkets(unittest.TestCase):
    def test_snapshot_has_49_markets(self): self.assertEqual(len(MARKETS), 49)
    def test_priced_majority(self):
        self.assertGreaterEqual(sum(1 for m in MARKETS if m.usd_job_cost_per_hour), 45)
    def test_fee_math_matches_live_fields(self):
        for raw, m in zip(RAW, MARKETS):
            if raw.get("nos_reward_per_second"):
                self.assertAlmostEqual(raw["nos_job_price_per_second"],
                    raw["nos_reward_per_second"] * (1 + raw["network_fee_percentage"]/100), places=9)
    def test_vram_from_metadata(self):
        m = next(x for x in MARKETS if x.slug == "nvidia-3090")
        self.assertEqual(m.vram_gb, 24); self.assertFalse(m.vram_inferred)
    def test_vram_inferred_flagged(self):
        m = next(x for x in MARKETS if x.slug == "nvidia-5090-community")
        self.assertEqual(m.vram_gb, 32); self.assertTrue(m.vram_inferred)
    def test_cost_estimate(self):
        m = next(x for x in MARKETS if x.slug == "nvidia-3090")
        self.assertAlmostEqual(estimate_cost_usd(m, 60), 0.1745 * 1.1, places=6)
        self.assertAlmostEqual(estimate_cost_usd(m, 30), 0.1745 * 1.1 / 2, places=6)

class TestRoute(unittest.TestCase):
    def test_cheapest_16gb_is_community_3090_or_cheaper_fit(self):
        out = route(MARKETS, Workload(vram_gb=16, minutes=60, profile="cheapest"))
        rec = out["recommendation"]; self.assertIsNotNone(rec)
        self.assertGreaterEqual(rec["vram_gb"], 18.4)
        self.assertLess(rec["est_cost_usd"], 0.20)
    def test_deterministic(self):
        a = route(MARKETS, Workload(vram_gb=20, minutes=90))
        b = route(MARKETS, Workload(vram_gb=20, minutes=90))
        self.assertEqual(a, b)
    def test_budget_filters(self):
        out = route(MARKETS, Workload(vram_gb=8, minutes=60, budget_usd=0.05))
        self.assertTrue(all(r["est_cost_usd"] <= 0.05 for r in out["ranked"]))
    def test_premium_only(self):
        out = route(MARKETS, Workload(vram_gb=16, minutes=60, allow_community=False))
        self.assertTrue(all(r["type"] == "PREMIUM" for r in out["ranked"]))
    def test_impossible_vram_no_recommendation(self):
        out = route(MARKETS, Workload(vram_gb=2000, minutes=60))
        self.assertIsNone(out["recommendation"]); self.assertEqual(out["eligible_count"], 0)
    def test_fastest_prefers_big_gpu(self):
        out = route(MARKETS, Workload(vram_gb=24, minutes=60, profile="fastest"))
        self.assertGreaterEqual(out["recommendation"]["throughput"], 44)
        self.assertNotIn("8x-", out["recommendation"]["slug"])
    def test_savings_reported(self):
        out = route(MARKETS, Workload(vram_gb=16, minutes=120, profile="cheapest"))
        self.assertGreater(out["savings"]["vs_median_eligible_pct"], 30)
    def test_bad_profile_rejected(self):
        with self.assertRaises(ValueError): route(MARKETS, Workload(profile="yolo"))
    def test_reasons_present(self):
        out = route(MARKETS, Workload(vram_gb=16, minutes=60))
        self.assertTrue(out["recommendation"]["reasons"])

class TestTemplates(unittest.TestCase):
    def test_all_templates_valid(self):
        for kind in TEMPLATE_KINDS:
            self.assertEqual(validate_job_definition(build_job_definition(kind)), [], kind)
    def test_vllm_shape(self):
        job = build_job_definition("vllm", model="Qwen/Qwen2.5-14B-Instruct", vram_gb=24)
        self.assertEqual(job["version"], "0.1"); self.assertEqual(job["ops"][0]["args"]["expose"], 8000)
        self.assertEqual(job["meta"]["system_requirements"]["required_vram"], 24)
    def test_validator_catches_problems(self):
        bad = {"version": "9", "type": "vm", "ops": [{"id": "a", "type": "container/run", "args": {}}]}
        self.assertGreaterEqual(len(validate_job_definition(bad)), 3)
    def test_validator_flags_embedded_secret(self):
        job = build_job_definition("batch"); job["ops"][0]["args"]["env"]["X"] = "api_key=abc"
        self.assertTrue(any("secret" in p for p in validate_job_definition(job)))
    def test_unknown_template(self):
        with self.assertRaises(ValueError): build_job_definition("nope")

class TestMCP(unittest.TestCase):
    def test_tools_list(self):
        resp = handle({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
        self.assertEqual(len(resp["result"]["tools"]), 3)
    def test_route_tool(self):
        out = call_tool("nosroute_route", {"vram_gb": 16, "minutes": 60})
        self.assertIsNotNone(out["recommendation"])
    def test_template_tool(self):
        out = call_tool("nosroute_template", {"kind": "ollama"})
        self.assertEqual(out["validation_problems"], [])
    def test_unknown_method(self):
        resp = handle({"jsonrpc": "2.0", "id": 9, "method": "bogus"})
        self.assertEqual(resp["error"]["code"], -32601)

if __name__ == "__main__":
    unittest.main(verbosity=2)

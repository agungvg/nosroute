"""nosroute CLI: markets | route | template | validate. Read-only; never posts a job."""
from __future__ import annotations
import argparse, json, pathlib, sys
from .core import Workload, fetch_markets, parse_markets, route
from .templates import TEMPLATE_KINDS, build_job_definition, validate_job_definition

SNAPSHOT = pathlib.Path(__file__).resolve().parents[2] / "evidence" / "markets-snapshot.json"

def load_markets(live: bool):
    if live:
        return fetch_markets(), "live https://api.nosana.com/markets"
    return parse_markets(json.loads(SNAPSHOT.read_text())), f"snapshot {SNAPSHOT.name} (2026-12-25)"

def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="nosroute", description="Deterministic GPU job router for Nosana (read-only planner).")
    sub = p.add_subparsers(dest="cmd", required=True)
    m = sub.add_parser("markets"); m.add_argument("--live", action="store_true"); m.add_argument("--min-vram", type=float, default=0)
    r = sub.add_parser("route"); r.add_argument("--live", action="store_true")
    r.add_argument("--vram", type=float, default=16); r.add_argument("--minutes", type=float, default=60)
    r.add_argument("--budget", type=float); r.add_argument("--profile", default="balanced",
        choices=["cheapest", "balanced", "fastest", "reliable"])
    r.add_argument("--overhead", type=float, default=15); r.add_argument("--premium-only", action="store_true")
    r.add_argument("--top", type=int, default=5)
    t = sub.add_parser("template"); t.add_argument("kind", choices=list(TEMPLATE_KINDS))
    t.add_argument("--model", default=""); t.add_argument("--vram", type=int, default=16)
    v = sub.add_parser("validate"); v.add_argument("file")
    a = p.parse_args(argv)
    if a.cmd == "markets":
        markets, src = load_markets(a.live)
        rows = [x for x in markets if (x.vram_gb or 0) >= a.min_vram and x.usd_job_cost_per_hour]
        rows.sort(key=lambda x: x.usd_job_cost_per_hour)
        print(f"# {len(rows)} priced markets from {src}")
        for x in rows:
            print(f"{x.slug:34s} {x.type:9s} {x.vram_gb or 0:5.0f}GB  ${x.usd_job_cost_per_hour:.4f}/hr  {x.address}")
        return 0
    if a.cmd == "route":
        markets, src = load_markets(a.live)
        out = route(markets, Workload(vram_gb=a.vram, minutes=a.minutes, budget_usd=a.budget,
                    profile=a.profile, overhead_pct=a.overhead, allow_community=not a.premium_only), top=a.top)
        out["source"] = src
        print(json.dumps(out, indent=2))
        return 0 if out["recommendation"] else 2
    if a.cmd == "template":
        job = build_job_definition(a.kind, model=a.model, vram_gb=a.vram)
        problems = validate_job_definition(job)
        print(json.dumps(job, indent=2))
        if problems:
            print("VALIDATION: " + "; ".join(problems), file=sys.stderr); return 2
        return 0
    job = json.loads(pathlib.Path(a.file).read_text())
    problems = validate_job_definition(job)
    print("VALID" if not problems else "INVALID: " + "; ".join(problems))
    return 0 if not problems else 2

if __name__ == "__main__":
    raise SystemExit(main())

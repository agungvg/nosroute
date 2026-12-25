"""Deterministic routing / pricing core.

Data source: the public Nosana markets API (GET https://api.nosana.com/markets).
Each market carries `usd_reward_per_hour` (host reward), `nos_reward_per_second`,
`nos_job_price_per_second` and `network_fee_percentage`. In the live snapshot taken
2026-12-25, nos_job_price_per_second == 1.1 * nos_reward_per_second and
network_fee_percentage == 10 for priced markets, so the USD job cost estimate is
usd_reward_per_hour * (1 + network_fee_percentage/100). That is an *estimate*
derived from public fields, not a quote: the authoritative price is the NOS
price per second at post time. NosRoute never posts a job and never signs.
"""
from __future__ import annotations
import json, math, re, urllib.request
from dataclasses import dataclass, field, asdict

MARKETS_URL = "https://api.nosana.com/markets"

# Fallback VRAM (GB) when market metadata omits it. Values are the card's
# nominal framebuffer; flagged as inferred in every output that uses them.
VRAM_FALLBACK = [
    ("8x-pro6000", 768), ("8x-a5000", 192), ("pro6000", 96), ("pro-6000", 96),
    ("6000-ada", 48), ("a100-80gb", 80), ("a100-40gb", 40), ("h100", 80),
    ("a6000", 48), ("a5000", 24), ("a4000", 16), ("a40", 48),
    ("5090", 32), ("5080", 16), ("5070", 12), ("4090", 24), ("4080", 16),
    ("4070", 12), ("4060", 8), ("3090", 24), ("3080", 10), ("3070", 8), ("3060", 12),
]
# Relative throughput proxy (deterministic, documented, not a benchmark claim).
THROUGHPUT = [
    ("8x-pro6000", 100), ("pro6000", 62), ("pro-6000", 62), ("h100", 58),
    ("5090", 55), ("6000-ada", 48), ("a100-80gb", 46), ("a100-40gb", 42),
    ("4090", 44), ("5080", 40), ("a6000", 34), ("a40", 30), ("4080", 32),
    ("5070", 30), ("3090", 27), ("a5000", 26), ("4070", 24), ("3080", 21),
    ("a4000", 17), ("3070", 16), ("4060", 15), ("3060", 11), ("8x-a5000", 80),
]

def _lookup(table, slug, default):
    for key, val in table:
        if key in slug:
            return val
    return default

@dataclass
class Market:
    slug: str
    name: str
    address: str
    type: str                      # PREMIUM | COMMUNITY | OTHER
    usd_reward_per_hour: float | None
    nos_job_price_per_second: float
    network_fee_percentage: float
    vram_gb: float | None
    vram_inferred: bool
    throughput: float

    @property
    def usd_job_cost_per_hour(self) -> float | None:
        if not self.usd_reward_per_hour:
            return None
        return self.usd_reward_per_hour * (1 + self.network_fee_percentage / 100.0)

def parse_markets(raw: list[dict]) -> list[Market]:
    out = []
    for m in raw:
        slug = str(m.get("slug", ""))
        vram, inferred = None, False
        for meta in m.get("metadata") or []:
            if meta.get("key") == "vram":
                hit = re.search(r"([0-9.]+)", str(meta.get("value", "")))
                if hit:
                    vram = float(hit.group(1))
        if vram is None:
            vram = float(_lookup(VRAM_FALLBACK, slug, 0)) or None
            inferred = vram is not None
        out.append(Market(
            slug=slug, name=str(m.get("name", slug)), address=str(m.get("address", "")),
            type=str(m.get("type", "OTHER")),
            usd_reward_per_hour=m.get("usd_reward_per_hour"),
            nos_job_price_per_second=float(m.get("nos_job_price_per_second") or 0),
            network_fee_percentage=float(m.get("network_fee_percentage") or 0),
            vram_gb=vram, vram_inferred=inferred,
            throughput=float(_lookup(THROUGHPUT, slug, 10)),
        ))
    return out

def fetch_markets(url: str = MARKETS_URL, timeout: int = 20) -> list[Market]:
    req = urllib.request.Request(url, headers={"User-Agent": "nosroute/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return parse_markets(json.loads(resp.read().decode()))

@dataclass
class Workload:
    vram_gb: float = 16
    minutes: float = 60
    budget_usd: float | None = None
    profile: str = "balanced"      # cheapest | balanced | fastest | reliable
    overhead_pct: float = 15       # KV-cache / fragmentation headroom
    allow_community: bool = True
    min_throughput: float = 0
    allow_cluster: bool = False   # multi-GPU cluster markets (8x ...) are opt-in

    @property
    def required_vram(self) -> float:
        return self.vram_gb * (1 + self.overhead_pct / 100.0)

def estimate_cost_usd(market: Market, minutes: float) -> float | None:
    per_hour = market.usd_job_cost_per_hour
    return None if per_hour is None else per_hour * minutes / 60.0

@dataclass
class RouteResult:
    market: Market
    est_cost_usd: float
    est_cost_nos: float
    score: float
    reasons: list[str] = field(default_factory=list)
    def to_dict(self):
        d = asdict(self.market)
        d.update(est_cost_usd=round(self.est_cost_usd, 6), est_cost_nos=round(self.est_cost_nos, 6),
                 score=round(self.score, 4), reasons=self.reasons,
                 usd_job_cost_per_hour=round(self.market.usd_job_cost_per_hour, 6))
        return d

PROFILES = {  # weights: cost, throughput, headroom-fit, reliability(premium)
    "cheapest": (0.80, 0.05, 0.10, 0.05),
    "balanced": (0.50, 0.25, 0.15, 0.10),
    "fastest":  (0.15, 0.70, 0.05, 0.10),
    "reliable": (0.30, 0.15, 0.10, 0.45),
}

def route(markets: list[Market], workload: Workload, top: int = 5) -> dict:
    """Rank eligible markets. Pure function: same inputs -> same ranking."""
    if workload.profile not in PROFILES:
        raise ValueError(f"unknown profile {workload.profile!r}; choose {sorted(PROFILES)}")
    if workload.minutes <= 0 or workload.vram_gb <= 0:
        raise ValueError("vram_gb and minutes must be positive")
    eligible, rejected = [], []
    for m in markets:
        why = []
        cost = estimate_cost_usd(m, workload.minutes)
        if cost is None or m.nos_job_price_per_second <= 0:
            why.append("unpriced market (no public USD/NOS price)")
        if m.vram_gb is None or m.vram_gb < workload.required_vram:
            why.append(f"VRAM {m.vram_gb}GB < required {workload.required_vram:.1f}GB (incl. {workload.overhead_pct:g}% overhead)")
        if not workload.allow_community and m.type == "COMMUNITY":
            why.append("community market excluded by policy")
        if not workload.allow_cluster and ("8x-" in m.slug or (m.vram_gb or 0) >= 192):
            why.append("multi-GPU cluster market excluded (allow_cluster=False)")
        if m.throughput < workload.min_throughput:
            why.append(f"throughput proxy {m.throughput:g} < floor {workload.min_throughput:g}")
        if cost is not None and workload.budget_usd is not None and cost > workload.budget_usd:
            why.append(f"est. ${cost:.4f} over budget ${workload.budget_usd:.4f}")
        (rejected if why else eligible).append((m, cost, why))
    results: list[RouteResult] = []
    if eligible:
        costs = [c for _, c, _ in eligible]
        lo, hi = min(costs), max(costs)
        # Log scale: eligible costs span ~100x (single GPU -> 8x cluster), so a
        # linear normalization would make every single-GPU market look equally cheap.
        w_cost, w_thr, w_fit, w_rel = PROFILES[workload.profile]
        for m, cost, _ in eligible:
            cost_s = 1.0 if hi == lo else 1 - (math.log(cost) - math.log(lo)) / (math.log(hi) - math.log(lo))
            thr_s = m.throughput / 100.0
            waste = max(0.0, (m.vram_gb - workload.required_vram) / m.vram_gb)
            fit_s = 1 - waste
            rel_s = 1.0 if m.type == "PREMIUM" else 0.55
            score = w_cost*cost_s + w_thr*thr_s + w_fit*fit_s + w_rel*rel_s
            reasons = [
                f"{m.vram_gb:g}GB VRAM fits {workload.required_vram:.1f}GB required" + (" (VRAM inferred from GPU model)" if m.vram_inferred else ""),
                f"est. ${cost:.4f} for {workload.minutes:g} min (${m.usd_job_cost_per_hour:.4f}/hr incl. {m.network_fee_percentage:g}% network fee)",
                f"{m.type.lower()} market, throughput proxy {m.throughput:g}/100",
            ]
            if cost == lo:
                reasons.append("cheapest eligible market")
            results.append(RouteResult(m, cost, m.nos_job_price_per_second * workload.minutes * 60, score, reasons))
        results.sort(key=lambda r: (-r.score, r.est_cost_usd, r.market.slug))
    ranked = results[:top]
    savings = None
    if len(results) > 1:
        ordered = sorted(r.est_cost_usd for r in results)
        median = ordered[len(ordered)//2] if len(ordered) % 2 else (ordered[len(ordered)//2-1] + ordered[len(ordered)//2]) / 2
        best = ranked[0].est_cost_usd
        savings = {"median_eligible_usd": round(median, 6),
                   "vs_median_eligible_usd": round(median - best, 6),
                   "vs_median_eligible_pct": round(100 * (median - best) / median, 2) if median else 0}
    return {
        "workload": {**asdict(workload), "required_vram_gb": round(workload.required_vram, 2)},
        "eligible_count": len(results), "rejected_count": len(rejected),
        "recommendation": ranked[0].to_dict() if ranked else None,
        "ranked": [r.to_dict() for r in ranked],
        "savings": savings,
        "rejected_sample": [{"slug": m.slug, "why": why} for m, _, why in rejected[:8]],
        "note": "Estimate from public market fields; authoritative price is NOS/second at post time. NosRoute does not post jobs or sign transactions.",
    }

# Nosana Grants — application draft (NosRoute)

> Draft for the applicant to review and submit at grants.nosana.com. Not submitted.
> Program facts checked 2026-12-25: $5,000–$50,000, milestone-based in USDC/NOS/GPU
> credits, rolling applications, committee review ~2 weeks, rubric = technical
> approach / ecosystem impact / roadmap clarity / team track record / depth of
> Nosana compute usage.

## Applicant
- Name: Agung Premana (Lyso)
- GitHub: https://github.com/agungvg
- Project: NosRoute — GPU job router & cost optimizer for Nosana
- Repo: https://github.com/agungvg/nosroute
- Demo: https://nosroute.vercel.app
- Video: video/nosroute-demo.mp4 in repo (110 seconds)

## Project overview
NosRoute is an open-source routing layer between a workload and Nosana's GPU
markets. Given VRAM, runtime, budget and a routing profile (cheapest / balanced /
fastest / reliable), it reads the public markets API, filters to eligible markets
with explicit rejection reasons, ranks them deterministically, estimates USD + NOS
cost from public price fields, and generates a schema-validated Nosana job
definition (ollama, vllm, embeddings, image-gen, agent-sandbox, batch). It ships
as a Python library, CLI, MCP server for agents, and a web demo — already built,
tested (24 unit tests), and demonstrated on real market data (49 markets;
16 GB/60 min cheapest route est. $0.144 vs $0.479 median eligible).

## How it uses Nosana compute (depth)
Every route terminates in a Nosana job definition for a specific market address.
Grant milestones convert routing into posted jobs: milestone 1 posts and manages
real jobs (target: 100 routed jobs with a public GPU-hour/cost report), milestone 2
runs a benchmark harness across markets (hundreds of GPU-minutes of standardized
inference jobs), milestone 3 operates a gateway whose traffic is Nosana job
posting by agents under budget guardrails. GPU credits are therefore not overhead —
they are the product's fuel, and usage is measurable on-network.

## Roadmap & milestones — $15,000 total
| # | Milestone | Deliverables (verifiable) | Timeline | Amount |
|---|---|---|---|---|
| 1 | Live posting loop | @nosana/kit integration (post/extend/stop/status/endpoint) with user-owned wallet/credits; CLI `post` flow with explicit confirmation; public report of first 100 routed jobs (market, cost est. vs actual, GPU hours) | Weeks 1–4 | $5,000 |
| 2 | Measured throughput | Benchmark harness + published dataset (tokens/sec, $/1k tokens per market for 2 reference models); router upgraded from proxy to measured data; methodology doc | Weeks 5–8 | $5,000 |
| 3 | Agent gateway | Hosted MCP/HTTP gateway with per-agent budget caps and approval thresholds; template gallery; docs site; onboarding of first external agent builders (target 10) | Weeks 9–12 | $5,000 |

Tranche release per verified milestone, per program rules. A USDC/NOS/credits mix
is welcome; credits portion would fund milestone 1–2 compute directly.

## Technical approach
Deterministic scoring (log-scale cost normalization — eligible costs span ~100× —
throughput, VRAM-fit waste, tier reliability), eligibility filters with reasons,
transparent pricing derivation (host reward × (1+fee), verified against
`nos_job_price_per_second = 1.1 × nos_reward_per_second` in the live data),
schema-validated templates with secret-embedding refusal. Zero-dependency Python
core keeps the router auditable and embeddable; posting integrates the official
@nosana/kit SDK rather than reimplementing chain logic. NosRoute never custodies
keys: users sign with their own wallet/credits.

## Ecosystem impact
Converts dashboard browsing into posted jobs; spreads demand to long-tail
community hosts via cheapest-fit routing; gives autonomous agents a callable,
budget-aware path onto Nosana — a demand segment that cannot use a dashboard.
All code MIT open source; benchmark dataset published openly.

## Team
Agung Premana (Lyso), solo builder (GitHub @agungvg). Track record: ships complete
open-source tooling end-to-end — this application itself arrives with working
code, tests, demo and video rather than slides alone. Solo-builder risk is
contained by milestone gating and open-source deliverables at every step.

## Risks & mitigations
- Market/API changes → router reads live API with snapshot fallback; schema pinned to public docs, validator tests catch drift.
- Throughput proxy inaccuracy → milestone 2 replaces it with measured data; proxy is labelled as such today.
- Agent overspend → gateway budget caps + approval thresholds are a milestone-3 deliverable; today the tool is read-only by design.

## What is NOT claimed
No job has been posted to Nosana from this project yet, and no network deployment
is claimed. The demo runs on real public market data; live posting is milestone 1.

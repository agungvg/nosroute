# NosRoute — pitch

## One line
The routing layer between an agent's workload and Nosana's GPU markets: deterministic market selection, honest cost estimates, and validated job definitions — via CLI, MCP, and web.

## Problem
Nosana supply is fragmented by design: 49 markets in the public API today, spanning community RTX 3060s (~$0.036/hr est.) to Pro 6000/H100-class premium markets (~$2.34/hr est.), with different VRAM, tiers and prices. Demand-side tooling has not kept up. A builder (or an autonomous agent with a budget) must manually answer: *which market fits my model, what will an hour actually cost, and what job definition do I post?* Wrong answers waste money (oversized GPU), time (OOM restarts), or trust (community node for a production demo). As agents start spending compute budgets autonomously, "eyeball the dashboard" stops being an option — they need a callable, explainable decision.

## Solution (already built, open source)
NosRoute reads the public markets API and, given VRAM/runtime/budget/profile:
1. filters to eligible markets with a stated reason for every rejection;
2. ranks deterministically (log-scale cost, throughput, VRAM-fit, tier reliability) under four profiles: cheapest / balanced / fastest / reliable;
3. emits USD + NOS cost estimates derived transparently from public fields;
4. generates a schema-validated Nosana job definition (ollama, vllm, embeddings, image-gen, agent-sandbox, batch) ready to post with the Nosana CLI/SDK.
Interfaces: Python library, CLI, MCP server for agents, single-file web demo. 24 unit tests. Zero dependencies.

## Why Nosana wins
- **More jobs posted, fewer abandoned**: lowering the "which market?" friction converts dashboard visitors into posted jobs, especially agent-driven demand that cannot eyeball anything.
- **Better market utilization**: cheapest-fit routing pushes small models onto small community GPUs instead of defaulting to a 4090 — demand spreads across the long tail of hosts.
- **Compute depth**: every route ends in a real Nosana job definition; grant milestones measure posted jobs and GPU hours, not page views.

## Traction / evidence so far
- Built and tested against the live public API (snapshot + live mode; see EVIDENCE.md for worked examples: 16 GB/60 min cheapest route $0.144 vs $0.479 median eligible).
- Public repo (github.com/agungvg/nosroute), live web demo (nosroute.vercel.app), 110s demo video in repo. No live job posted yet — stated plainly; that is milestone 1 and needs credits/wallet.

## Roadmap (grant milestones, $15,000 ask)
1. **Live posting loop** — post/extend/stop via @nosana/kit with user-owned wallet/credits, job status + endpoint retrieval, first 100 routed jobs / GPU-hour report. ($5,000)
2. **Measured throughput** — benchmark harness posting standardized inference jobs across markets; replace the throughput proxy with measured tokens/sec and $/1k-tokens routing. ($5,000)
3. **Agent gateway** — hosted MCP/HTTP gateway with budget guardrails (per-agent caps, approval thresholds), template gallery, docs and community onboarding. ($5,000)

## Team
Agung Premana (Lyso), solo builder, GitHub @agungvg — ships open-source agent/compute tooling and hackathon projects end-to-end (router, CLI/MCP, demo, tests in this repo are representative). Solo risk is mitigated by milestone-gated tranches and a fully open-source codebase the ecosystem keeps regardless.

## Ask
$15,000 milestone-based (USDC/NOS/GPU credits mix welcome — credits directly fund milestone 1–2 job posting and benchmarking). Details: GRANT-APPLICATION-DRAFT.md.

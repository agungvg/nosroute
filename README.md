# NosRoute — GPU job router & cost optimizer for Nosana

![NosRoute logo](assets/logo-256.png)

**Tell it the workload. It ranks every Nosana GPU market that actually fits — and hands you a validated job definition.**

Nosana's network has dozens of GPU markets (49 in the public API snapshot of 2026-12-25: RTX 3060 community at an estimated $0.036/hr up to Pro 6000 class cards at $2.34/hr). Builders — and increasingly their agents — still pick a market by eyeballing a dashboard. Pick too big and you burn budget on idle VRAM; pick too small and the job OOMs; pick community when you needed premium reliability and the demo dies mid-pitch.

NosRoute is a deterministic, explainable router over the public Nosana markets API:

- **Eligibility first**: VRAM fit with a configurable overhead (default 15% for KV cache/fragmentation), budget cap, premium/community policy, throughput floor, cluster-market opt-in. Every rejection carries a reason.
- **Four profiles** — `cheapest`, `balanced`, `fastest`, `reliable` — weighted over log-scale cost, throughput proxy, VRAM-fit waste, and market tier. Same inputs, same ranking, every time (unit-tested).
- **Honest pricing**: USD estimates are derived from public fields (host reward × (1 + network fee)) and labelled as estimates; NOS cost uses the market's public `nos_job_price_per_second`. See [EVIDENCE.md](EVIDENCE.md).
- **Job-definition templates** for ollama, vllm, embeddings, image-gen, agent-sandbox and batch, built to the public Nosana schema and checked by a local validator that also refuses embedded secrets (job definitions are pinned to IPFS — public).
- **CLI + MCP server**, zero dependencies, Python 3.10+. Agents can route before they spend.

NosRoute is a planner: it never posts a job, holds no keys, and signs nothing. Posting stays with the human/agent owner via the Nosana CLI/SDK and their own wallet or credits.

## Quick start

```bash
git clone https://github.com/agungvg/nosroute && cd nosroute

# Rank markets for a 16 GB / 60 min workload (bundled snapshot, works offline)
PYTHONPATH=src python3 -m nosroute.cli route --vram 16 --minutes 60 --profile cheapest

# Same, against the live public API
PYTHONPATH=src python3 -m nosroute.cli route --live --vram 24 --minutes 120 --profile balanced

# List priced markets
PYTHONPATH=src python3 -m nosroute.cli markets --live --min-vram 24

# Generate + validate a job definition
PYTHONPATH=src python3 -m nosroute.cli template vllm --model Qwen/Qwen2.5-14B-Instruct --vram 24 > job.json
PYTHONPATH=src python3 -m nosroute.cli validate job.json
```

Example output (snapshot data): a 16 GB / 60 min `cheapest` route recommends
`nvidia-3090-community` at an estimated **$0.1440** vs a $0.4787 median eligible
market — 28 markets were eligible, 21 rejected with reasons. Full worked
examples in [EVIDENCE.md](EVIDENCE.md).

## MCP (for agents)

```bash
PYTHONPATH=src python3 -m nosroute.mcp_server
```

Tools: `nosroute_route`, `nosroute_template`, `nosroute_markets` (JSON-RPC 2.0 over stdio, no dependencies).

## Web demo

Live: **https://nosroute.vercel.app** · Repo: https://github.com/agungvg/nosroute · Video: `video/nosroute-demo.mp4` (110s)

`web/index.html` is a single-file interactive demo (mobile-first): sliders for VRAM/runtime/budget, profile switcher, ranked table, copyable job definition. It tries a live fetch of `api.nosana.com/markets` and falls back to the bundled snapshot, labelling the source either way.

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v   # 24 tests
```

## Layout

| Path | What |
|---|---|
| `src/nosroute/core.py` | Market parsing, pricing, deterministic routing |
| `src/nosroute/templates.py` | Job-definition templates + validator |
| `src/nosroute/cli.py` | `nosroute` CLI |
| `src/nosroute/mcp_server.py` | MCP stdio server |
| `examples/` | Generated job definitions (all validated) |
| `evidence/` | Raw public-API snapshot used for tests/demo |
| `web/index.html` | Interactive demo |
| `video/` | Demo video |
| `PITCH.md`, `GRANT-APPLICATION-DRAFT.md`, `DEMO-SCRIPT.md` | Grant package |

## Status & honesty box

Working today: router, templates, validator, CLI, MCP, web demo, tests — all on real public market data. **Not yet done:** posting a live job to the Nosana network (needs the applicant's wallet/credits; that is grant milestone 1), and measured per-market throughput (today a documented proxy; milestone 2). No deployment on Nosana is claimed anywhere in this repo.

Built by Agung Premana (Lyso, GitHub [@agungvg](https://github.com/agungvg)) for the Nosana Grants Program. MIT licensed. Not affiliated with Nosana.

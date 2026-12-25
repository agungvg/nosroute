# NosRoute — demo script (~100 seconds)

Format: screen recording of the web demo + terminal, captions on. Video file: `video/nosroute-demo.mp4`.

| Time | Visual | Narration / caption |
|---|---|---|
| 0:00–0:10 | Logo coin, title | "NosRoute — the GPU job router for Nosana. Tell it the workload; it picks the market." |
| 0:10–0:25 | Web demo, KPI row | "Nosana has 49 GPU markets, from about four cents an hour to over two dollars. Picking by eye wastes money or OOMs your model." |
| 0:25–0:45 | Sliders: 16 GB, 60 min, Cheapest | "Sixteen gigabytes, one hour, cheapest profile. NosRoute filters every market that fits — with 15% VRAM overhead — and ranks them deterministically." |
| 0:45–1:00 | Recommendation card | "Winner: RTX 3090 community, an estimated fourteen cents — about 70% below the median eligible market. Every rejection has a stated reason." |
| 1:00–1:15 | Profile switch to Reliable / Fastest | "Need production reliability or raw speed? One tap re-ranks: premium 3090, or the 5090. Same inputs, same ranking, every time." |
| 1:15–1:30 | Job definition + Copy | "It hands you a validated Nosana job definition — ollama, vLLM, embeddings, image-gen — ready to post with your own wallet or credits. NosRoute never signs." |
| 1:30–1:45 | Terminal: CLI + MCP | "Agents get the same brain: a CLI and an MCP server, zero dependencies, 24 tests, open source." |
| 1:45–1:55 | Roadmap card | "Grant milestones: live posting loop, measured throughput benchmarks, and an agent gateway with budget guardrails. NosRoute — route before you spend." |

Honesty note for the presenter: prices shown are estimates from public market
fields; no live job is posted in the demo. Say so if asked — it is milestone 1.

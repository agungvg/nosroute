# Evidence — public Nosana API snapshot

Fetched 2026-12-25 (Asia/Jakarta) from the public endpoint `GET https://api.nosana.com/markets` (HTTP 200, no auth). Raw response: `markets-snapshot.json` in this folder.

- Markets returned: **49** (28 premium, 20 community, 1 other)
- Priced markets (public USD + NOS price): **48**; unpriced/reserved are excluded by the router with a stated reason.
- Single-GPU estimated job cost range: **$0.0360–$2.3430/hr** (host reward × (1+network fee); fee field = 10% on priced markets, and `nos_job_price_per_second = 1.1 × nos_reward_per_second` verified in tests).
- VRAM comes from market `metadata` where present; where absent (several community markets) NosRoute infers nominal framebuffer from the GPU model and flags it `vram_inferred: true` in every output.
- Job-definition schema follows the public docs at learn.nosana.com (version 0.1, type container, ops container/run, meta.system_requirements.required_vram), checked 2026-12-25.
- Grants program facts (range, rubric, ~2-week review, milestone tranches in USDC/NOS/credits) from grants.nosana.com, checked 2026-12-25.

## Worked examples (snapshot data, deterministic)

- 8GB / 60min / cheapest: **nvidia-3060-community** est. $0.0360 (41 eligible, median $0.3850)
- 16GB / 60min / cheapest: **nvidia-3090-community** est. $0.1440 (28 eligible, median $0.4787)
- 16GB / 60min / reliable: **nvidia-3090** est. $0.1920 (28 eligible, median $0.4787)
- 24GB / 120min / balanced: **nvidia-5090** est. $0.9999 (18 eligible, median $1.2699)
- 40GB / 240min / balanced: **nvidia-a6000-community** est. $1.1999 (14 eligible, median $2.7501)
- 70GB / 60min / fastest: **nvidia-pro6000-community** est. $0.6600 (4 eligible, median $1.9713)

## Honest gaps

- No job has been posted to Nosana from this project yet; posting needs the applicant's wallet/credits and is milestone 1 of the grant plan. Nothing here claims a live deployment on the network.
- USD figures are estimates derived from public fields; the authoritative price is NOS/second at post time.
- Throughput is a documented relative proxy per GPU class, not a measured benchmark; milestone 2 replaces it with measured tokens/sec per market.
- The web demo tries a live fetch of the markets API and falls back to this snapshot, labelling which source it used.

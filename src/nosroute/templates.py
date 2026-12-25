"""Nosana job-definition templates + a strict local validator.

Schema follows the public Nosana docs (learn.nosana.com, job-definition schema,
checked 2026-12-25): top-level version="0.1", type="container", meta.trigger,
meta.system_requirements.required_vram, ops[] each {id, type="container/run",
args{image, cmd, gpu, expose, env, shm_size}}. Templates are starting points a
human reviews before posting; nothing here submits a job.
"""
from __future__ import annotations

TEMPLATE_KINDS = ("ollama", "vllm", "embeddings", "image-gen", "agent-sandbox", "batch")

def build_job_definition(kind: str, model: str = "", vram_gb: int = 16, port: int | None = None) -> dict:
    kind = kind.lower()
    if kind not in TEMPLATE_KINDS:
        raise ValueError(f"unknown template {kind!r}; choose {list(TEMPLATE_KINDS)}")
    if kind == "ollama":
        model = model or "qwen2.5:14b"; port = port or 11434
        op = {"id": "ollama", "type": "container/run", "args": {
            "image": "docker.io/ollama/ollama:latest", "gpu": True, "expose": port,
            "env": {"OLLAMA_HOST": f"0.0.0.0:{port}", "OLLAMA_MODEL": model},
            "cmd": ["sh", "-c", f"ollama serve & sleep 5 && ollama pull {model} && wait"]}}
    elif kind == "vllm":
        model = model or "Qwen/Qwen2.5-14B-Instruct"; port = port or 8000
        op = {"id": "vllm", "type": "container/run", "args": {
            "image": "docker.io/vllm/vllm-openai:latest", "gpu": True, "expose": port, "shm_size": "8g",
            "cmd": ["--model", model, "--host", "0.0.0.0", "--port", str(port), "--gpu-memory-utilization", "0.92"]}}
    elif kind == "embeddings":
        model = model or "BAAI/bge-m3"; port = port or 8080
        op = {"id": "embeddings", "type": "container/run", "args": {
            "image": "ghcr.io/huggingface/text-embeddings-inference:latest", "gpu": True, "expose": port,
            "cmd": ["--model-id", model, "--port", str(port)]}}
    elif kind == "image-gen":
        model = model or "stabilityai/stable-diffusion-xl-base-1.0"; port = port or 7860
        op = {"id": "image-gen", "type": "container/run", "args": {
            "image": "docker.io/nosana/comfyui:latest", "gpu": True, "expose": port, "shm_size": "8g",
            "env": {"MODEL_ID": model},
            "cmd": ["python", "main.py", "--listen", "0.0.0.0", "--port", str(port)]}}
    elif kind == "agent-sandbox":
        port = port or 8888
        op = {"id": "agent-sandbox", "type": "container/run", "args": {
            "image": "docker.io/nosana/pytorch-jupyter:2.0.0", "gpu": True, "expose": port, "shm_size": "8g",
            "env": {"AGENT_MODEL": model or "qwen2.5:14b"},
            "cmd": ["jupyter", "lab", "--ip=0.0.0.0", f"--port={port}", "--no-browser", "--allow-root"]}}
    else:  # batch: finite job, no exposed port, exits when done
        op = {"id": "batch", "type": "container/run", "args": {
            "image": "docker.io/pytorch/pytorch:latest", "gpu": True, "shm_size": "8g",
            "env": {"MODEL_ID": model or "BAAI/bge-m3"},
            "cmd": ["python", "-c", "import torch; print(torch.cuda.get_device_name(0))"]}}
    return {"version": "0.1", "type": "container",
            "meta": {"trigger": "cli", "system_requirements": {"required_vram": vram_gb}},
            "ops": [op]}

def validate_job_definition(job: dict) -> list[str]:
    """Return a list of schema problems ([] means locally valid)."""
    problems = []
    if not isinstance(job, dict):
        return ["job definition must be a JSON object"]
    if job.get("version") != "0.1":
        problems.append('version must be "0.1"')
    if job.get("type") != "container":
        problems.append('type must be "container"')
    ops = job.get("ops")
    if not isinstance(ops, list) or not ops:
        problems.append("ops must be a non-empty array")
        return problems
    seen = set()
    for i, op in enumerate(ops):
        if not isinstance(op, dict):
            problems.append(f"ops[{i}] must be an object"); continue
        oid = op.get("id")
        if not oid or not isinstance(oid, str):
            problems.append(f"ops[{i}].id is required")
        elif oid in seen:
            problems.append(f"duplicate op id {oid!r}")
        seen.add(oid)
        if op.get("type") not in ("container/run", "container/create-volume"):
            problems.append(f"ops[{i}].type must be container/run")
        args = op.get("args")
        if not isinstance(args, dict):
            problems.append(f"ops[{i}].args is required"); continue
        if op.get("type") == "container/run" and not args.get("image"):
            problems.append(f"ops[{i}].args.image is required")
        expose = args.get("expose")
        ports = expose if isinstance(expose, list) else [expose] if expose is not None else []
        for p in ports:
            if not isinstance(p, int) or not (1 <= p <= 65535):
                problems.append(f"ops[{i}].args.expose port {p!r} out of range")
        env = args.get("env", {})
        if not isinstance(env, dict) or not all(isinstance(v, str) for v in env.values()):
            problems.append(f"ops[{i}].args.env values must be strings")
        # Secret hygiene: job definitions are pinned to IPFS, so refuse obvious secrets.
        blob = str(args).lower()
        for marker in ("secret_access_key", "private_key", "password=", "api_key="):
            if marker in blob:
                problems.append(f"ops[{i}] looks like it embeds a secret ({marker}); job definitions are public on IPFS")
    meta = job.get("meta", {})
    if isinstance(meta, dict):
        req = (meta.get("system_requirements") or {}).get("required_vram")
        if req is not None and (not isinstance(req, (int, float)) or req <= 0):
            problems.append("meta.system_requirements.required_vram must be positive")
    return problems

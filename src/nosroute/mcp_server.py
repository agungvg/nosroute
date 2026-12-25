"""Minimal MCP stdio server (JSON-RPC 2.0, no dependencies).

Tools: nosroute_route, nosroute_template, nosroute_markets.
Read-only planner: it never posts a job, holds no keys, signs nothing.
Run: python3 -m nosroute.mcp_server   (with PYTHONPATH=src)
"""
from __future__ import annotations
import json, sys
from .cli import load_markets
from .core import Workload, route
from .templates import TEMPLATE_KINDS, build_job_definition, validate_job_definition

TOOLS = [
    {"name": "nosroute_route", "description": "Rank Nosana GPU markets for a workload (VRAM, minutes, budget, profile) with cost estimates and reasons.",
     "inputSchema": {"type": "object", "properties": {
        "vram_gb": {"type": "number", "default": 16}, "minutes": {"type": "number", "default": 60},
        "budget_usd": {"type": "number"}, "profile": {"type": "string", "enum": ["cheapest", "balanced", "fastest", "reliable"], "default": "balanced"},
        "premium_only": {"type": "boolean", "default": False}, "live": {"type": "boolean", "default": False}}}},
    {"name": "nosroute_template", "description": "Build a validated Nosana job definition (ollama/vllm/embeddings/image-gen/agent-sandbox/batch).",
     "inputSchema": {"type": "object", "properties": {
        "kind": {"type": "string", "enum": list(TEMPLATE_KINDS)}, "model": {"type": "string"},
        "vram_gb": {"type": "integer", "default": 16}}, "required": ["kind"]}},
    {"name": "nosroute_markets", "description": "List priced Nosana GPU markets sorted by estimated USD/hour.",
     "inputSchema": {"type": "object", "properties": {"min_vram_gb": {"type": "number", "default": 0}, "live": {"type": "boolean", "default": False}}}},
]

def call_tool(name: str, args: dict) -> dict:
    if name == "nosroute_route":
        markets, src = load_markets(bool(args.get("live")))
        out = route(markets, Workload(vram_gb=args.get("vram_gb", 16), minutes=args.get("minutes", 60),
                    budget_usd=args.get("budget_usd"), profile=args.get("profile", "balanced"),
                    allow_community=not args.get("premium_only", False)))
        out["source"] = src; return out
    if name == "nosroute_template":
        job = build_job_definition(args["kind"], model=args.get("model", ""), vram_gb=args.get("vram_gb", 16))
        return {"job_definition": job, "validation_problems": validate_job_definition(job)}
    if name == "nosroute_markets":
        markets, src = load_markets(bool(args.get("live")))
        rows = sorted((m for m in markets if m.usd_job_cost_per_hour and (m.vram_gb or 0) >= args.get("min_vram_gb", 0)),
                      key=lambda m: m.usd_job_cost_per_hour)
        return {"source": src, "markets": [{"slug": m.slug, "type": m.type, "vram_gb": m.vram_gb,
                "usd_per_hour_est": round(m.usd_job_cost_per_hour, 4), "address": m.address} for m in rows]}
    raise ValueError(f"unknown tool {name}")

def handle(msg: dict) -> dict | None:
    method, mid = msg.get("method"), msg.get("id")
    if method == "initialize":
        result = {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}},
                  "serverInfo": {"name": "nosroute", "version": "0.1.0"}}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        params = msg.get("params", {})
        try:
            payload = call_tool(params.get("name", ""), params.get("arguments") or {})
            result = {"content": [{"type": "text", "text": json.dumps(payload, indent=2)}]}
        except Exception as exc:  # surface as tool error, keep server alive
            result = {"content": [{"type": "text", "text": f"error: {exc}"}], "isError": True}
    elif method and method.startswith("notifications/"):
        return None
    else:
        return {"jsonrpc": "2.0", "id": mid, "error": {"code": -32601, "message": f"method not found: {method}"}}
    return {"jsonrpc": "2.0", "id": mid, "result": result}

def main() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            resp = handle(json.loads(line))
        except Exception as exc:
            resp = {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}}
        if resp is not None:
            print(json.dumps(resp), flush=True)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

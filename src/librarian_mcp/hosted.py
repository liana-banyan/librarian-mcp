"""
Hosted HTTP entrypoint for librarian-mcp on Cloud Run.

Exposes two read-only tools (librarian_context, prose_provenance) via
streamable-http MCP transport.  Record/metrics/opt-in tools are intentionally
excluded from the hosted surface (local-only via pip).

Rate limiting: 60 req/min/IP via sliding-window middleware.
Logging: structured JSON (referrer, user-agent, tool, latency).

Usage:
    python -m librarian_mcp.hosted          # local dev
    gunicorn librarian_mcp.hosted:app       # production (Cloud Run)

Environment:
    PORT            — listen port (default 8080, Cloud Run sets this)
    RATE_LIMIT      — requests/min/IP (default 60)
"""

from __future__ import annotations

import json
import logging
import os
import time
from collections import defaultdict
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated, Any, Optional

from mcp.server.fastmcp import FastMCP
from mcp.server.fastmcp.server import TransportSecuritySettings
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import FileResponse, HTMLResponse, JSONResponse, Response
from starlette.routing import Mount, Route
from starlette.staticfiles import StaticFiles

from librarian_mcp.context import build_packet, log_context_query
from librarian_mcp.server import prose_provenance as _prose_provenance

logger = logging.getLogger("librarian-hosted")
logging.basicConfig(
    level=logging.INFO,
    format='{"time":"%(asctime)s","level":"%(levelname)s","msg":"%(message)s"}',
)

PORT = int(os.environ.get("PORT", "8080"))
RATE_LIMIT = int(os.environ.get("RATE_LIMIT", "60"))

# ─── Rate limiter (sliding window per IP) ────────────────────────────────────

_request_log: dict[str, list[float]] = defaultdict(list)


class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Any) -> Response:
        forwarded = request.headers.get("x-forwarded-for", "")
        client_ip = forwarded.split(",")[0].strip() if forwarded else (request.client.host if request.client else "unknown")
        now = time.time()
        window = _request_log[client_ip]
        cutoff = now - 60.0
        _request_log[client_ip] = [t for t in window if t > cutoff]

        if len(_request_log[client_ip]) >= RATE_LIMIT:
            return JSONResponse(
                {"error": "rate_limited", "retry_after_seconds": 60},
                status_code=429,
                headers={"Retry-After": "60"},
            )
        _request_log[client_ip].append(now)
        return await call_next(request)


# ─── Referrer/UA logging middleware ───────────────────────────────────────────

class RequestLogMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next: Any) -> Response:
        start = time.time()
        response = await call_next(request)
        elapsed = time.time() - start
        forwarded = request.headers.get("x-forwarded-for", "")
        real_ip = forwarded.split(",")[0].strip() if forwarded else (request.client.host if request.client else "unknown")
        logger.info(json.dumps({
            "path": str(request.url.path),
            "method": request.method,
            "referrer": request.headers.get("referer", ""),
            "user_agent": request.headers.get("user-agent", ""),
            "client_ip": real_ip,
            "status": response.status_code,
            "latency_ms": round(elapsed * 1000, 1),
        }))
        return response


# ─── Hosted MCP server (read-only subset) ────────────────────────────────────

hosted_mcp = FastMCP(
    "librarian-mcp-hosted",
    stateless_http=True,
    host="0.0.0.0",
    port=PORT,
    transport_security=TransportSecuritySettings(
        enable_dns_rebinding_protection=False,
    ),
    instructions=(
        "Hosted read-only Librarian MCP endpoint. "
        "Two tools: librarian_context (intent-aware canonical memory) and "
        "prose_provenance (drift detection). "
        "Romulator 9000 — Chapter 1: The Librarian — v0.2.0"
    ),
)


@hosted_mcp.tool()
def librarian_context(
    intent: Annotated[
        str,
        'Intent string or JSON list. Options: "" (base only), "canonical", '
        '"outreach", "architecture", "founder_voice", "benchmark", "operational". '
        'Pass a JSON array for union: \'["benchmark", "founder_voice"]\'',
    ] = "",
    max_tokens: Annotated[int, "Maximum token budget for the memory packet (default 16000)"] = 16_000,
) -> dict[str, Any]:
    """Load the canonical memory packet for a specific intent.

    Returns a curated markdown packet assembled from the preload directory,
    scoped to the requested intent. Supports single intent strings and
    JSON-encoded lists for union queries. Enforces token budget with
    priority-based truncation.

    Returns: packet (markdown), sections_included (file paths), token_count,
    source_version (git SHA), truncation_note (if any files were removed).
    """
    parsed_intent: str | list[str] = intent
    if intent.startswith("["):
        try:
            parsed_intent = json.loads(intent)
        except json.JSONDecodeError:
            pass

    result = build_packet(intent=parsed_intent, max_tokens=max_tokens)
    log_context_query(parsed_intent, result["token_count"])
    return result


@hosted_mcp.tool()
def prose_provenance(
    canonical_path: Annotated[str, "Path to the canonical (original/golden) version of the document"],
    candidate_path: Annotated[str, "Path to the candidate (new/revised) version to check against canonical"],
    doc_type: Annotated[str, "Document type: letter | scaffold | proposal | tribute | generic"] = "generic",
    keystones: Annotated[
        Optional[str], "JSON array of keystone phrases to check (voice anchors that must be preserved)"
    ] = None,
    canonical_numbers: Annotated[Optional[str], "JSON array of canonical numbers/values to verify"] = None,
) -> dict[str, Any]:
    """Deterministic drift detection between two versions of any document.

    Checks for:
    - Keystone phrases (voice anchors) silently dropped from the candidate
    - Canonical numbers/values changed or removed
    - Section structure changes (headers added/removed)
    - Paragraph count delta (significant expansion or contraction)

    Returns a structured drift report with a severity verdict (clean/minor/significant/severe).
    """
    return _prose_provenance(
        canonical_path=canonical_path,
        candidate_path=candidate_path,
        doc_type=doc_type,
        keystones=keystones,
        canonical_numbers=canonical_numbers,
    )


# ─── Web static / UI routes ──────────────────────────────────────────────────

STATIC_DIR = Path(__file__).parent / "static"

async def index_handler(request: Request) -> Response:
    index_file = STATIC_DIR / "index.html"
    if index_file.exists():
        return FileResponse(str(index_file))
    return HTMLResponse(
        "<html><body><h1>Librarian MCP Hosted</h1>"
        "<p>Read-only MCP server active. Connect via Streamable HTTP.</p>"
        "</body></html>"
    )

routes = [
    Route("/", index_handler),
    Mount("/mcp", hosted_mcp.http_app()),
]

if STATIC_DIR.exists():
    routes.append(Mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static"))

app = Starlette(
    routes=routes,
    middleware=[
        Middleware(RequestLogMiddleware),
        Middleware(RateLimitMiddleware),
    ],
)


@asynccontextmanager
async def lifespan(app: Starlette) -> Any:
    yield

app.router.lifespan_context = lifespan


def main() -> None:
    import uvicorn
    uvicorn.run("librarian_mcp.hosted:app", host="0.0.0.0", port=PORT, reload=False)


if __name__ == "__main__":
    main()

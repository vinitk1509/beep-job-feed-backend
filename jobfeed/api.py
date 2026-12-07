"""FastAPI HTTP interface for the job feed."""
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse, JSONResponse

from jobfeed.feed import load, search

SERVICE_NAME = "Beep Job Feed API"
GITHUB_URL = "https://github.com/vinitk1509/beep-job-feed-backend"
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"

app = FastAPI(
    title=SERVICE_NAME,
    description="Search and filter cleaned job listings from the job feed dataset.",
    version="1.0.0",
)


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def root():
    """Minimal reviewer-friendly landing page for the API."""
    try:
        jobs = load(DATA_PATH)
        jobs_loaded = len(jobs)
        status_text = "Operational"
        status_class = "ok"
        status_code = 200
    except Exception:
        jobs_loaded = 0
        status_text = "Dataset unavailable"
        status_class = "err"
        status_code = 503

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{SERVICE_NAME}</title>
  <style>
    :root {{
      --bg: #f8fafc;
      --card: #ffffff;
      --text: #0f172a;
      --muted: #475569;
      --border: #e2e8f0;
      --accent: #2563eb;
      --ok-bg: #dcfce7;
      --ok-fg: #166534;
      --err-bg: #fee2e2;
      --err-fg: #991b1b;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 24px 16px;
      font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
    }}
    main {{
      max-width: 720px;
      margin: 0 auto;
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 24px;
    }}
    h1 {{ margin: 0 0 8px; font-size: 1.5rem; }}
    p {{ margin: 0 0 16px; color: var(--muted); }}
    .meta {{
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      margin-bottom: 20px;
      align-items: center;
    }}
    .badge {{
      display: inline-block;
      padding: 4px 10px;
      border-radius: 999px;
      font-size: 0.85rem;
      font-weight: 600;
    }}
    .badge.ok {{ background: var(--ok-bg); color: var(--ok-fg); }}
    .badge.err {{ background: var(--err-bg); color: var(--err-fg); }}
    .count {{ font-size: 0.9rem; color: var(--muted); }}
    .actions {{ display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 24px; }}
    .btn {{
      display: inline-block;
      padding: 9px 14px;
      border-radius: 6px;
      text-decoration: none;
      font-size: 0.9rem;
      font-weight: 600;
    }}
    .btn-primary {{ background: var(--accent); color: #ffffff; }}
    .btn-secondary {{
      background: #f1f5f9;
      color: var(--text);
      border: 1px solid var(--border);
    }}
    h2 {{ font-size: 1.05rem; margin: 0 0 10px; }}
    ul {{
      list-style: none;
      padding: 0;
      margin: 0;
      border: 1px solid var(--border);
      border-radius: 8px;
      overflow: hidden;
    }}
    li {{
      padding: 10px 12px;
      border-bottom: 1px solid var(--border);
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 8px;
      font-size: 0.9rem;
    }}
    li:last-child {{ border-bottom: none; }}
    a {{ color: var(--accent); }}
    code {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 0.85rem; }}
    .desc {{ color: var(--muted); }}
  </style>
</head>
<body>
  <main>
    <h1>{SERVICE_NAME}</h1>
    <p>Backend REST API serving deduplicated, city-normalized, and newest-first job listings.</p>
    <div class="meta">
      <span class="badge {status_class}">Status: {status_text}</span>
      <span class="count">Dataset records loaded: <strong>{jobs_loaded}</strong></span>
    </div>
    <div class="actions">
      <a class="btn btn-primary" href="/docs">Interactive API Docs (/docs)</a>
      <a class="btn btn-secondary" href="{GITHUB_URL}" target="_blank" rel="noopener noreferrer">GitHub Repository</a>
    </div>
    <h2>Available Endpoints</h2>
    <ul>
      <li><a href="/jobs"><code>GET /jobs</code></a><span class="desc">Fresher-only feed (default)</span></li>
      <li><a href="/jobs?city=Pune"><code>GET /jobs?city=Pune</code></a><span class="desc">Filter by city or alias</span></li>
      <li><a href="/jobs?q=analyst"><code>GET /jobs?q=analyst</code></a><span class="desc">Search by role title</span></li>
      <li><a href="/jobs?city=Pune&amp;q=analyst"><code>GET /jobs?city=Pune&amp;q=analyst</code></a><span class="desc">Combined city and role filter</span></li>
      <li><a href="/jobs?fresher_only=false"><code>GET /jobs?fresher_only=false</code></a><span class="desc">Include experienced roles</span></li>
      <li><a href="/health"><code>GET /health</code></a><span class="desc">Service and dataset health JSON</span></li>
    </ul>
  </main>
</body>
</html>"""
    return HTMLResponse(content=html, status_code=status_code)


@app.get("/health", summary="Check service and dataset health")
def health():
    """Verify that the dataset is accessible and return service health status."""
    try:
        jobs = load(DATA_PATH)
        if not isinstance(jobs, list):
            raise ValueError("Dataset must be a JSON list")
    except Exception:
        return JSONResponse(
            status_code=503,
            content={
                "status": "error",
                "service": SERVICE_NAME,
                "detail": "Dataset unavailable",
            },
        )
    return {
        "status": "ok",
        "service": SERVICE_NAME,
        "jobs_loaded": len(jobs),
    }


@app.get("/jobs", summary="Search job listings")
def get_jobs(
    city: Optional[str] = Query(
        default=None,
        description="Filter by city name or alias (case-insensitive, e.g. Pune, Bangalore).",
    ),
    q: Optional[str] = Query(
        default=None,
        description="Case-insensitive substring match against the job title (e.g. analyst).",
    ),
    fresher_only: bool = Query(
        default=True,
        description="When true, return only fresher-eligible roles (0-1 min years).",
    ),
):
    """Return deduplicated, city-normalized jobs sorted newest-first."""
    jobs = load(DATA_PATH)
    return search(jobs, city=city, role_contains=q, fresher_only=fresher_only)

"""FastAPI HTTP interface for the job feed."""
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Query

from jobfeed.feed import load, search

DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"

app = FastAPI(
    title="Job Feed API",
    description="Search and filter cleaned job listings from the job feed dataset.",
    version="1.0.0",
)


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

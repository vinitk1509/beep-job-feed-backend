# Notes

- **What broke:** `min_years` took `nums[-1]` (maximum instead of minimum), `normalize_city` checked `CITY_ALIASES` case-sensitively, and `dedupe` compared raw `company`, `title`, and `city` without case or city normalization.
- **What changed:** Updated `min_years` to return the smallest number, made `normalize_city` and `dedupe` case-insensitive with whitespace trimming, and implemented `search(jobs, city=None, role_contains=None, fresher_only=True)` in `jobfeed/feed.py` with newest-first sorting.
- **API & tests:** Added FastAPI `GET /jobs` in `jobfeed/api.py` (loading `data/jobs.json` via `pathlib.Path`), `requirements.txt`, `tests/test_search.py`, and `tests/test_api.py`.
- **Not implemented / discarded:** Skipped the frontend track (backend track selected); omitted caching, databases, and auth as unnecessary for a 325-record JSON dataset.

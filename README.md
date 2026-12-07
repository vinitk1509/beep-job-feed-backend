# job-feed-starter (Backend Track)

A Python job feed service that cleans, deduplicates, filters, and serves 325 fictional job listings from `data/jobs.json`.

## Requirements

- Python 3.12+
- Dependencies listed in `requirements.txt`: `fastapi`, `uvicorn`, `pytest`, `httpx`

## Installation

```bash
pip install -r requirements.txt
```

## Running Tests

```bash
python -m pytest -q
```

## Starting the API

```bash
uvicorn jobfeed.api:app --reload
```

Interactive API documentation is available at:
- Swagger UI: `http://127.0.0.1:8000/docs`
- OpenAPI schema: `http://127.0.0.1:8000/openapi.json`

## Endpoint & Examples

`GET /jobs` returns a JSON array of deduplicated, city-normalized jobs sorted newest-first (`posted_on` descending).

Query parameters:
- `city` (optional): Filter by city name or alias, case-insensitive (e.g., `Pune`, `Bangalore`).
- `q` (optional): Case-insensitive substring match against `title` (e.g., `analyst`).
- `fresher_only` (optional, default `true`): Include only fresher-eligible roles (`0-1` minimum years).

Example `curl` requests:

```bash
curl "http://127.0.0.1:8000/jobs"
curl "http://127.0.0.1:8000/jobs?city=Pune"
curl "http://127.0.0.1:8000/jobs?q=analyst"
curl "http://127.0.0.1:8000/jobs?city=Pune&q=analyst"
curl "http://127.0.0.1:8000/jobs?fresher_only=false"
curl "http://127.0.0.1:8000/jobs?city=Pune&q=analyst&fresher_only=false"
```

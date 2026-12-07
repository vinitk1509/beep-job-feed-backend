"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
from datetime import date
import json
import re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = (city or "").strip()
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = (experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (
            (j.get("company") or "").strip().lower(),
            (j.get("title") or "").strip().lower(),
            normalize_city(j.get("city")).lower(),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs) if is_fresher(j)]

def _posted_on_sort_key(job):
    """Sort valid ISO dates newest-first, placing missing/invalid dates last."""
    val = job.get("posted_on")
    if isinstance(val, str):
        s = val.strip()
        if s:
            try:
                parsed = date.fromisoformat(s[:10] if len(s) > 10 and s[10] in ("T", " ") else s)
                return (0, -parsed.toordinal())
            except ValueError:
                pass
    return (1, 0)

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter, deduplicate, normalize, and sort jobs newest-first."""
    results = (
        fresher_feed(jobs)
        if fresher_only
        else [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs)]
    )

    city_q = (city or "").strip()
    if city_q:
        target_city = normalize_city(city_q).lower()
        results = [j for j in results if j["city"].lower() == target_city]

    role_q = (role_contains or "").strip().lower()
    if role_q:
        results = [j for j in results if role_q in (j.get("title") or "").lower()]

    return sorted(results, key=_posted_on_sort_key)

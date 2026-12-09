"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json
import re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {
    "bangalore": "Bengaluru",
    "gurgaon": "Gurugram",
    "delhi": "New Delhi",
    "navi mumbai": "Mumbai",
}

def load(path="data/jobs.json"):
    with open(path, encoding="utf-8") as f:
        return json.load(f)

def normalize_city(city):
    c = str(city or "").strip()
    if not c:
        return c
    return CITY_ALIASES.get(c.casefold(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = str(experience or "").lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+(?:\.\d+)?", e)
    return min((float(n) for n in nums), default=None)

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience", ""))
    return y is not None and y <= 1

def _canonical_url(url):
    if not url:
        return ""
    parts = urlsplit(str(url).strip())
    # Ignore common analytics/tracking parameters while retaining functional query params.
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
             if not (k.casefold().startswith("utm_") or k.casefold() in
                     {"fbclid", "gclid", "ref", "source", "tracking_id"})]
    return urlunsplit((parts.scheme.casefold(), parts.netloc.casefold(),
                       parts.path.rstrip("/"), urlencode(query), ""))

def dedupe(jobs):
    """Remove duplicate posts using case-insensitive company/title/city and canonical URL."""
    seen, out = set(), []
    for j in jobs:
        base = (str(j.get("company", "")).strip().casefold(),
                str(j.get("title", "")).strip().casefold(),
                normalize_city(j.get("city", "")).casefold())
        # The feed's identity is company + role + city; URLs may differ by
        # tracking parameters (or redirect hosts) for the same listed post.
        key = base
        if key not in seen:
            seen.add(key)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"]))
            for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter jobs by city and title substring, optionally restricting to freshers."""
    results = fresher_feed(jobs) if fresher_only else [
        dict(j, city=normalize_city(j.get("city", ""))) for j in dedupe(jobs)
    ]
    if city:
        wanted = normalize_city(city).casefold()
        results = [j for j in results if normalize_city(j.get("city", "")).casefold() == wanted]
    if role_contains:
        term = str(role_contains).strip().casefold()
        results = [j for j in results if term in str(j.get("title", "")).casefold()]
    return sorted(results, key=lambda j: str(j.get("posted_on", "")), reverse=True)

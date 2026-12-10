"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

# Resolve from the package, not the current folder, so a server started anywhere finds the data.
DATA_PATH = Path(__file__).resolve().parent.parent / "data" / "jobs.json"
CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
TRACKING_PARAMS = {"ref", "fbclid", "gclid"}  # plus anything starting with utm_

def load(path=DATA_PATH):
    with open(path) as f:
        return json.load(f)

def _clean(text):
    """Lowercase and collapse whitespace, for case-insensitive comparisons."""
    return " ".join(str(text).split()).lower()

def normalize_city(city):
    c = " ".join(city.split())
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def canonical_url(url):
    """Same link with tracking params (utm_*, ref, gclid...) and a trailing slash removed."""
    p = urlsplit((url or "").strip())
    query = [(k, v) for k, v in parse_qsl(p.query)
             if not k.lower().startswith("utm_") and k.lower() not in TRACKING_PARAMS]
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/"), urlencode(query), ""))

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city + link), ignoring
    case, city spelling ("bangalore" = "Bengaluru") and tracking params on the link.
    Keeps the first copy."""
    seen, out = set(), []
    for j in jobs:
        k = (_clean(j["company"]), _clean(j["title"]),
             normalize_city(j["city"]).lower(), canonical_url(j.get("url")))
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def _normalized(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in jobs]

def fresher_feed(jobs):
    # Normalize first so city spellings compare equal, then filter, then dedupe.
    return dedupe([j for j in _normalized(jobs) if is_fresher(j)])

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter posts by city (any case or alias, e.g. "bangalore") and by a case-insensitive
    substring of the title. Returns cleaned, de-duplicated posts, newest first."""
    pool = fresher_feed(jobs) if fresher_only else dedupe(_normalized(jobs))
    if city and city.strip():
        want = normalize_city(city)
        pool = [j for j in pool if j["city"] == want]
    if role_contains and role_contains.strip():
        q = _clean(role_contains)
        pool = [j for j in pool if q in _clean(j["title"])]
    # posted_on is ISO YYYY-MM-DD, so string order is date order; id breaks ties stably.
    return sorted(pool, key=lambda j: (j.get("posted_on", ""), j.get("id", "")), reverse=True)

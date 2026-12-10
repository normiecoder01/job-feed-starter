"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
from difflib import SequenceMatcher
import json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

# def load(path="data/jobs.json"):
#     with open(path) as f:
#         return json.load(f)

def load(path="data/jobs.json"):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, list) else []
    except (OSError, json.JSONDecodeError):
        return []

# def normalize_city(city):
#     c = city.strip()
#     return CITY_ALIASES.get(c, c.title())

def normalize_city(city):
    if not city or not isinstance(city, str):
        return ""
    c = _norm_text(city).strip(".,;")
    return CITY_ALIASES.get(c, c.title())

# def min_years(experience):
#     """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
#     e = experience.lower()
#     if "fresher" in e or "intern" in e:
#         return 0
#     nums = re.findall(r"\d+", e)
#     return int(nums[-1]) if nums else None

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if not experience or not isinstance(experience, str):
        return None
    e = experience.lower()
    if re.search(r"\b(fresher|freshers|intern|internship|interns)\b", e):
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

# def is_fresher(job):
#     """A post is for freshers if it accepts 0 or 1 years."""
#     y = min_years(job["experience"])
#     return y is not None and y <= 1

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    if not isinstance(job, dict):
        return False
    y = min_years(job.get("experience"))
    return y is not None and y <= 1

# def dedupe(jobs):
#     """Remove the same post listed twice (same company + title + city)."""
#     seen, out = set(), []
#     for j in jobs:
#         k = (j["company"], j["title"], j["city"])
#         if k not in seen:
#             seen.add(k)
#             out.append(j)
#     return out


def _norm_text(val):
    if not isinstance(val, str):
        return ""
    return " ".join(val.lower().split())

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    if not jobs:
        return []
    seen, out = set(), []
    for j in jobs:
        if not isinstance(j, dict):
            continue
        k = (
            _norm_text(j.get("company")),
            _norm_text(j.get("title")),
            normalize_city(j.get("city")).lower(),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out
    
# def fresher_feed(jobs):
#     return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs) if is_fresher(j)]

def _fuzzy_match(needle, title):
    norm_title = _norm_text(title)
    if needle in norm_title:
        return True
    words = re.findall(r"[a-z0-9]+", norm_title)
    tokens = re.findall(r"[a-z0-9]+", needle)
    if not tokens:
        return True
    for tok in tokens:
        matched = any(
            tok in word or (len(tok) >= 3 and SequenceMatcher(None, tok, word).ratio() >= 0.72)
            for word in words
        )
        if not matched:
            return False
    return True

def search(jobs, city=None, role_contains=None, fresher_only=True, fuzzy=False):
    """Filter and sort jobs newest first."""
    if jobs is None:
        raise ValueError("jobs must not be None")
    if city is not None and not isinstance(city, str):
        raise TypeError("city must be a string")
    if role_contains is not None and not isinstance(role_contains, str):
        raise TypeError("role_contains must be a string")

    if fresher_only:
        results = fresher_feed(jobs)
    else:
        results = [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs)]

    if city and city.strip():
        target_city = normalize_city(city)
        results = [j for j in results if j["city"] == target_city]

    if role_contains and role_contains.strip():
        needle = _norm_text(role_contains)
        if fuzzy:
            results = [j for j in results if _fuzzy_match(needle, j.get("title"))]
        else:
            results = [j for j in results if needle in _norm_text(j.get("title"))]

    results.sort(key=lambda j: j.get("posted_on") or "", reverse=True)
    return results

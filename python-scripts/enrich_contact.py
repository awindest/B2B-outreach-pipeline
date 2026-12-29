"""
enrich_contact.py
=================
Paste this entire script into n8n's Code node (Python mode).

Node: 3 — Enrich Contact
Uses: People Data Labs free API (100 calls/month)
      Falls back to rule-based scoring if API unavailable
"""

import requests
import os

def enrich_and_score(person: dict, pdl_key: str) -> dict:
    """Enrich a single contact and compute lead score."""

    email     = person.get("email", "")
    first_name = person.get("first_name", "")
    last_name  = person.get("last_name", "")
    title      = person.get("title", "") or ""
    company    = (person.get("organization") or {}).get("name", "")
    employees  = (person.get("organization") or {}).get("estimated_num_employees", 0) or 0

    # ── PDL Enrichment ──────────────────────────────────────────
    enriched = {}
    if email and pdl_key and pdl_key != "your_pdl_api_key_here":
        try:
            r = requests.get(
                "https://api.peopledatalabs.com/v5/person/enrich",
                params={"email": email, "pretty": True},
                headers={"X-Api-Key": pdl_key},
                timeout=10
            )
            if r.status_code == 200:
                enriched = r.json().get("data", {})
        except Exception:
            pass  # Fall through to rule-based scoring

    # ── Lead Scoring ────────────────────────────────────────────
    score = 0

    # Company size (max 30 pts)
    if employees >= 201:  score += 30
    elif employees >= 51: score += 20
    elif employees >= 11: score += 10

    # Seniority from PDL or title keywords (max 40 pts)
    pdl_levels = enriched.get("job_title_levels", [])
    title_lower = title.lower()
    if any(s in pdl_levels for s in ["c_suite", "vp", "director"]):
        score += 40
    elif any(kw in title_lower for kw in ["cto", "ceo", "coo", "cpo", "chief"]):
        score += 40
    elif any(kw in title_lower for kw in ["vp", "vice president", "head of"]):
        score += 35
    elif any(kw in title_lower for kw in ["director", "lead", "principal"]):
        score += 25
    elif any(kw in title_lower for kw in ["manager", "senior", "sr."]):
        score += 15

    # Work email check (max 20 pts)
    personal_domains = ["gmail", "yahoo", "hotmail", "outlook", "icloud"]
    if email and not any(d in email for d in personal_domains):
        score += 20

    # Industry bonus (max 10 pts)
    industry = enriched.get("industry", "") or ""
    target_industries = ["saas", "software", "technology", "fintech",
                         "cloud", "cybersecurity", "data", "ai"]
    if any(ind in industry.lower() for ind in target_industries):
        score += 10

    # ── Build Result ────────────────────────────────────────────
    return {
        "email":       email,
        "first_name":  first_name,
        "last_name":   last_name,
        "title":       title,
        "company":     company,
        "employees":   employees,
        "score":       min(score, 100),  # cap at 100
        "email_valid": bool(email and "@" in email and "." in email.split("@")[-1]),
        "industry":    industry or enriched.get("industry", ""),
        "linkedin":    enriched.get("linkedin_url", ""),
        "location":    enriched.get("location_name", ""),
        "data_source": "apollo+pdl",
        "enriched":    bool(enriched),
    }


# ── n8n entry point ─────────────────────────────────────────────
# items[0].json is the output from the HTTP Request node (Apollo)
pdl_api_key = _env.get("PDL_API_KEY", "")
people_list = items[0].json.get("people", [])

results = []
for person in people_list:
    enriched_contact = enrich_and_score(person, pdl_api_key)
    results.append({"json": enriched_contact})

# Return at least one item so downstream nodes don't break
if not results:
    results = [{"json": {"error": "No people returned from Apollo"}}]

return results

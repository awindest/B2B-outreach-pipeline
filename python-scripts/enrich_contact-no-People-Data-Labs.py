# Node: "Code in Python" (Run Once for All Items)
# Scores Apollo contacts. No third-party enrichment, imports or env vars.

PERSONAL = ("gmail", "yahoo", "hotmail", "outlook", "icloud")
INDUSTRIES = ("saas", "software", "technology", "fintech", "cloud", "cybersecurity", "data")

def words(text):
    return " " + " ".join("".join(c if c.isalnum() else " " for c in text.lower()).split()) + " "

def has(text, terms):
    w = words(text)
    return any(words(t) in w for t in terms)

def score_contact(person):
    email = person.get("email") or ""
    title = person.get("title") or ""
    org = person.get("organization") or {}
    employees = org.get("estimated_num_employees") or 0
    industry = org.get("industry") or ""
    domain = email.split("@")[-1].lower() if "@" in email else ""

    score = 0
    if employees >= 201:  score += 30
    elif employees >= 51: score += 20
    elif employees >= 11: score += 10

    if has(title, ["cto", "ceo", "coo", "cpo", "chief"]):      score += 40
    elif has(title, ["vp", "vice president", "head of"]):      score += 35
    elif has(title, ["director", "lead", "principal"]):        score += 25
    elif has(title, ["manager", "senior", "sr"]):              score += 15

    if domain and domain.split(".")[0] not in PERSONAL:        score += 20
    if has(industry, INDUSTRIES + ("ai",)):                    score += 10

    return {
        "email": email,
        "first_name": person.get("first_name") or "",
        "last_name": person.get("last_name") or "",
        "title": title,
        "company": org.get("name") or "",
        "employees": employees,
        "score": min(score, 100),
        "email_valid": "." in domain,
        "industry": industry,
        "linkedin": person.get("linkedin_url") or "",
        "location": ", ".join(x for x in (person.get("city"), person.get("country")) if x),
        "data_source": "apollo",
    }

people = _items[0]["json"].get("people", []) if _items else []
results = [{"json": score_contact(p)} for p in people]
return results or [{"json": {"error": "No people returned from Apollo"}}]

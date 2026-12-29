"""
analytics_report.py
===================
Paste this into n8n Code node (Python) for Node 11 — Analytics.

Queries MongoDB, computes KPIs, posts to Slack.
"""

from pymongo import MongoClient
from datetime import datetime, timedelta
import requests

def run_report(_env, items):
    mongo_uri = _env.get("MONGO_URI", "")
    slack_url = _env.get("SLACK_WEBHOOK_URL", "")

    # ── Connect to MongoDB ──────────────────────────────────────
    client = MongoClient(mongo_uri, serverSelectionTimeoutMS=5000)
    db  = client["outreach_pipeline"]
    col = db["contact_intelligence"]
    evt = db["email_events"]

    # ── Date range: last 7 days ─────────────────────────────────
    cutoff = datetime.utcnow() - timedelta(days=7)

    # ── Aggregate metrics ───────────────────────────────────────
    total_fetched   = col.count_documents({"created_at": {"$gte": cutoff}})
    total_qualified = col.count_documents({"created_at": {"$gte": cutoff}, "score": {"$gte": 70}})
    total_emailed   = col.count_documents({"created_at": {"$gte": cutoff}, "email_sent": True})
    total_opened    = col.count_documents({"created_at": {"$gte": cutoff}, "email_opened": True})
    total_nurture   = col.count_documents({"nurture": True})

    # Top industries
    pipeline = [
        {"$match": {"created_at": {"$gte": cutoff}, "score": {"$gte": 70}}},
        {"$group": {"_id": "$industry", "count": {"$sum": 1}}},
        {"$sort": {"count": -1}},
        {"$limit": 3}
    ]
    top_industries = [r["_id"] or "unknown" for r in col.aggregate(pipeline)]

    # ── Compute rates ────────────────────────────────────────────
    def pct(num, denom):
        return round(num / denom * 100, 1) if denom else 0.0

    qual_rate  = pct(total_qualified, total_fetched)
    open_rate  = pct(total_opened, total_emailed)

    # ── Format Slack message ─────────────────────────────────────
    industries_str = ", ".join(top_industries) if top_industries else "N/A"
    msg = (
        f"*📊 Weekly Outreach Report — {datetime.utcnow().strftime('%d %b %Y')}*\n"
        f"─────────────────────────\n"
        f"*Leads Fetched:*  {total_fetched}\n"
        f"*Qualified (≥70):* {total_qualified} ({qual_rate}%)\n"
        f"*Emailed:*        {total_emailed}\n"
        f"*Opened:*         {total_opened} ({open_rate}%)\n"
        f"*In Nurture:*     {total_nurture}\n"
        f"*Top Industries:* {industries_str}\n"
        f"─────────────────────────\n"
        f"_Pipeline: n8n · MongoDB · Python · HubSpot_"
    )

    # ── Post to Slack ────────────────────────────────────────────
    slack_status = "skipped (no webhook set)"
    if slack_url and slack_url != "your_slack_webhook_url_here":
        r = requests.post(slack_url, json={"text": msg}, timeout=10)
        slack_status = "sent" if r.ok else f"failed ({r.status_code})"

    client.close()

    return [{
        "json": {
            "report_date":      datetime.utcnow().isoformat(),
            "total_fetched":    total_fetched,
            "total_qualified":  total_qualified,
            "total_emailed":    total_emailed,
            "total_opened":     total_opened,
            "total_nurture":    total_nurture,
            "qual_rate_pct":    qual_rate,
            "open_rate_pct":    open_rate,
            "top_industries":   top_industries,
            "slack_status":     slack_status,
        }
    }]


# n8n entry point
return run_report(_env, items)

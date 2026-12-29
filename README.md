# B2B SaaS Sales & Outreach Automation Pipeline

**Stack:** n8n · Python · JavaScript · MongoDB · MySQL · REST APIs · Docker

A fully functional, end-to-end B2B sales automation pipeline that runs entirely in Docker — no cloud account required. Built as a portfolio project to demonstrate production-grade automation engineering, multi-API orchestration, and containerised infrastructure.

---

## Live Workflow

![n8n Workflow Canvas](./workflow-screenshot.png)
*The complete 15-node pipeline running in n8n — from scheduled lead fetch through enrichment, CRM sync, personalised email sequencing, and Slack analytics reporting.*

---

## What It Does

The pipeline runs on a 6-hour schedule and automates the full top-of-funnel sales process:

1. **Lead Sourcing** — Fetches ICP-matched leads from Apollo.io (CTO / VP Engineering / Head of Product at 11–200 employee companies)
2. **Contact Enrichment** — Python script enriches each lead via People Data Labs (seniority, industry, LinkedIn URL)
3. **Lead Scoring** — Scores contacts 0–100 based on ICP fit; falls back to rule-based scoring if the API is unavailable
4. **MongoDB Upsert** — Stores all enriched leads in the `contact_intelligence` collection, deduplicated by email
5. **Intelligent Routing** — Leads scoring ≥ 70 with a valid email route to HubSpot CRM; others are archived to MySQL for nurture
6. **Personalised Outreach** — Sends a tailored Email #1 via Brevo SMTP using live contact fields (`first_name`, `company`, `industry`)
7. **72-Hour Wait** — Pipeline pauses before checking engagement
8. **Open Tracking** — Polls the Brevo API to check whether the email was opened
9. **Follow-up Logic** — Sends a calendar-linked follow-up to engaged leads; marks unresponsive contacts as `nurture: true` in MongoDB
10. **Analytics Reporting** — Python script queries MongoDB aggregation pipelines and posts KPI summaries to Slack

---

## Quick Start

### Prerequisites
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running

### 1. Clone and start the stack

```bash
git clone https://github.com/createwithathuldas/B2B_Outreach_Pipeline
cd b2b-outreach-pipeline
docker-compose up -d
```

Wait ~30 seconds for all containers to initialise, then access the services:

| Service        | URL                      | Credentials                                               |
|----------------|--------------------------|-----------------------------------------------------------|
| **n8n**        | http://localhost:5678    | `admin` / `outreach2026`                                  |
| **MongoDB UI** | http://localhost:8081    | `admin` / `outreach2026`                                  |
| **MySQL UI**   | http://localhost:8080    | server: `mysql` · user: `outreach` · pass: `outreach2026` |

### 2. Verify all containers are healthy

```bash
docker-compose ps
# All 5 containers should show "healthy" or "Up"
```

### 3. Add your API keys

Open `docker-compose.yml` and populate the environment variables:

```yaml
- APOLLO_API_KEY=your_key_here
- PDL_API_KEY=your_key_here
- BREVO_SMTP_KEY=your_key_here
- HUBSPOT_TOKEN=your_key_here
- SLACK_WEBHOOK_URL=your_webhook_here
```

Restart n8n to apply changes:

```bash
docker-compose restart n8n
```

### 4. Import the workflow

1. Open http://localhost:5678 and log in
2. Click **≡ menu → Import from file**
3. Select `B2B_Outreach_Pipeline.json`
4. Save → toggle **Active**

---

## Free API Keys

All integrations used in this project have generous free tiers — no credit card required to run the pipeline.

| Service              | Purpose                          | Free Tier                        | Sign Up |
|----------------------|----------------------------------|----------------------------------|---------|
| **Apollo.io**        | Lead database                    | 50 exports/month                 | https://app.apollo.io |
| **People Data Labs** | Contact enrichment               | 100 API calls/month              | https://www.peopledatalabs.com |
| **Hunter.io**        | Email finder & verifier          | 25 searches/month                | https://hunter.io |
| **HubSpot**          | CRM                              | Unlimited contacts, free forever | https://www.hubspot.com/products/crm |
| **Brevo**            | Transactional email + tracking   | 300 emails/day                   | https://www.brevo.com |
| **Slack**            | Reporting webhook                | Free workspace                   | https://slack.com |
| **MongoDB Atlas**    | Cloud backup (optional)          | Free M0 cluster                  | https://cloud.mongodb.com |

---

## Architecture

```
Schedule Trigger (every 6h)
        │
        ▼
[Node 1] HTTP Request → Apollo.io API
        │    POST /v1/mixed_people/search
        │    ICP filter: CTO · VP Engineering · Head of Product
        │    Company size: 11–50 · 51–200 employees · 10 leads/run
        ▼
[Node 2] Code in Python → People Data Labs API
        │    Enriches: seniority, industry, LinkedIn URL
        │    Scores: 0–100 based on ICP fit
        │    Fallback: rule-based scoring if API unavailable
        ▼
[Node 3] Find and Update Documents → MongoDB
        │    Collection: contact_intelligence
        │    Upsert by email (deduplication)
        ▼
[Node 4] IF: score ≥ 70 AND email_valid = true
        │
    TRUE ──────────────────────────────────┐
        │                              FALSE ▼
        ▼                    [Node 5b] Insert rows in a table → MySQL
[Node 5a] Create or update a contact          Table: low_score_leads
        │    HubSpot upsert: email,            Columns: email, score, reason
        │    first_name, last_name,
        │    job_title, company
        ▼
[Node 6] Send an Email → Brevo SMTP
        │    Subject: "Quick question for {{ first_name }}"
        │    Personalised with company + industry fields
        ▼
[Node 7] Wait — 72 hours
        │
        ▼
[Node 8] HTTP Request → Brevo API
        │    GET /v3/smtp/emails?email={{ email }}&limit=5
        │    Checks open status via API key header
        ▼
[Node 9] Code in JavaScript
        │    Parses Brevo response → sets email_opened flag
        ▼
[Node 10] IF: email_opened = true
        │
   TRUE ──────────────────────────────────┐
        │                            FALSE ▼
        ▼                  [Node 11b] Update documents → MongoDB
[Node 11a] Send an Email1                    Set: nurture=true, nurture_day=0
        │    Subject: "Re: Quick question for {{ first_name }}"
        │    Body: Calendly booking link + industry personalisation
        ▼
[Node 12] Code in Python
        │    Queries MongoDB aggregation pipelines
        │    Computes: open rate, qualification rate, reply rate
        └──→ Posts KPI summary to Slack webhook
```

---

## Node Reference

| # | Node Name | Type | Purpose |
|---|-----------|------|---------|
| 1 | Schedule Trigger | Trigger | Fires every 6 hours |
| 2 | HTTP Request | Apollo.io API | Fetches 10 ICP-matched leads |
| 3 | Code in Python | `enrich_contact.py` | PDL enrichment + ICP scoring |
| 4 | Find and update documents | MongoDB | Upserts to `contact_intelligence` |
| 5 | If | Condition | Routes on score ≥ 70 + valid email |
| 6a | Create or update a contact | HubSpot | CRM sync for qualified leads |
| 6b | Insert rows in a table | MySQL | Archives low-score leads |
| 7 | Send an Email | Brevo SMTP | Sends personalised Email #1 |
| 8 | Wait | Delay | 72-hour pause |
| 9 | HTTP Request1 | Brevo API | Checks email open status |
| 10 | Code in JavaScript | Logic | Parses open flag from Brevo response |
| 11 | If1 | Condition | Branches on email_opened |
| 12a | Send an Email1 | Brevo SMTP | Follow-up with Calendly link |
| 12b | Update documents1 | MongoDB | Marks unresponsive leads as nurture |
| 13 | Code in Python1 | `analytics_report.py` | Queries MongoDB + posts to Slack |

---

## ICP Targeting

The Apollo.io query is pre-configured to target decision-makers at growth-stage B2B SaaS companies:

```json
{
  "person_titles": ["CTO", "VP Engineering", "Head of Product"],
  "organization_num_employees_ranges": ["11,50", "51,200"],
  "per_page": 10
}
```

To adjust targeting, edit the **HTTP Request** node body directly in n8n.

---

## Email Templates

**Email #1 — Initial Outreach**
```
Subject: Quick question for {{ first_name }}

Hi {{ first_name }},

I noticed {{ company }} is scaling fast in the {{ industry }} space.
We help teams like yours [value prop].
Worth a quick call this week?

Best, Athul
```

**Email #2 — Follow-up (sent only if Email #1 was opened)**
```
Subject: Re: Quick question for {{ first_name }}

Hi {{ first_name }}, glad you had a look.
Here's my calendar: [Calendly link]
Would love to show you what we do for {{ industry }} teams.
```

---

## Project Structure

```
b2b-outreach-pipeline/
├── docker-compose.yml              ← Main config — add API keys here
├── README.md
├── B2B_Outreach_Pipeline.json      ← Import directly into n8n
├── n8n-data/                       ← n8n workflows + credentials (auto-created)
├── mongo-data/                     ← MongoDB data files (auto-created)
├── mysql-data/                     ← MySQL data files (auto-created)
├── python-scripts/
│   ├── enrich_contact.py           ← Node 3: PDL enrichment + ICP scoring
│   └── analytics_report.py         ← Node 13: MongoDB aggregation + Slack report
└── sample-data/
    ├── mongo-init.js               ← Auto-runs: creates collections + indexes
    └── mysql-init.sql              ← Auto-runs: creates tables + sample data
```

---

## Common Commands

```bash
# Start the full stack
docker-compose up -d

# Stop everything (data is preserved)
docker-compose down

# Restart a single service
docker-compose restart n8n

# Stream logs
docker-compose logs -f n8n
docker-compose logs -f mongo

# Full reset — WARNING: deletes all data
docker-compose down -v
rm -rf n8n-data mongo-data mysql-data
docker-compose up -d

# Check container health
docker-compose ps

# Open a shell inside the n8n container
docker exec -it n8n sh
```

---

## Resume Bullet Points

```
• Designed and deployed a 15-node B2B SaaS outreach automation pipeline in n8n,
  integrating Apollo.io, People Data Labs, HubSpot, and Brevo REST APIs for
  ICP-targeted lead sourcing, enrichment, CRM sync, and email sequencing.

• Implemented Python-based contact enrichment and ICP lead scoring (0–100) with
  a rule-based fallback, routing qualified leads (score ≥ 70) to HubSpot CRM
  and archiving low-score contacts to MySQL for future nurture campaigns.

• Built an open-tracking follow-up sequence using the Brevo API — automatically
  sending calendar-linked emails to engaged prospects and flagging unresponsive
  leads for nurture, reducing manual follow-up effort to zero.

• Containerised the full stack using Docker Compose (n8n, MongoDB 7.0, MySQL 8.0),
  enabling zero-dependency local deployment and simulating production-grade
  infrastructure. Workflow importable via a single JSON file.

• Built an automated analytics layer querying MongoDB aggregation pipelines and
  posting weekly KPI summaries (open rate, qualification rate, reply rate) to Slack
  via incoming webhooks.
```

---

## Demo Walkthrough

1. Start the stack 5 minutes before a demo: `docker-compose up -d`
2. **Import the workflow** via `B2B_Outreach_Pipeline.json` if starting fresh
3. **n8n canvas** — walk through each node left to right, explain the two branching conditions (score gate + open-tracking gate)
4. **Trigger manually** — demonstrate a lead flowing through in real time
5. **Mongo Express** — show live documents in the `contact_intelligence` collection
6. **Adminer (MySQL UI)** — show the `low_score_leads` table to highlight multi-database architecture
7. **Python scripts** — open `enrich_contact.py` to walk through the enrichment and scoring logic

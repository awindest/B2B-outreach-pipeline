// ============================================================
//  MongoDB Init Script
//  Runs automatically on first container start
//  Creates: collections, indexes, and 3 sample leads
// ============================================================

db = db.getSiblingDB('outreach_pipeline');

// ── contact_intelligence collection ──────────────────────────
db.createCollection('contact_intelligence');

db.contact_intelligence.createIndex({ "email": 1 }, { unique: true });
db.contact_intelligence.createIndex({ "score": -1 });
db.contact_intelligence.createIndex({ "created_at": -1 });
db.contact_intelligence.createIndex({ "nurture": 1 });
db.contact_intelligence.createIndex({ "status": 1 });

// Sample leads so you can see data immediately in Mongo Express
db.contact_intelligence.insertMany([
  {
    email: "priya.sharma@techstartup.io",
    first_name: "Priya",
    last_name: "Sharma",
    title: "VP of Engineering",
    company: "TechStartup IO",
    employees: 85,
    score: 85,
    industry: "saas",
    linkedin: "linkedin.com/in/priya-sharma-vpe",
    email_valid: true,
    email_sent: false,
    email_opened: false,
    nurture: false,
    status: "new",
    data_source: "apollo_api",
    created_at: new Date(),
    updated_at: new Date()
  },
  {
    email: "rahul.mehta@growthco.com",
    first_name: "Rahul",
    last_name: "Mehta",
    title: "CTO",
    company: "GrowthCo",
    employees: 142,
    score: 95,
    industry: "fintech",
    linkedin: "linkedin.com/in/rahul-mehta-cto",
    email_valid: true,
    email_sent: true,
    email_opened: true,
    nurture: false,
    status: "follow_up_sent",
    data_source: "apollo_api",
    created_at: new Date(Date.now() - 3 * 24 * 60 * 60 * 1000),
    updated_at: new Date()
  },
  {
    email: "anita.patel@smallbiz.net",
    first_name: "Anita",
    last_name: "Patel",
    title: "Marketing Manager",
    company: "SmallBiz Net",
    employees: 12,
    score: 35,
    industry: "retail",
    linkedin: "",
    email_valid: true,
    email_sent: false,
    email_opened: false,
    nurture: false,
    status: "disqualified",
    data_source: "apollo_api",
    created_at: new Date(Date.now() - 1 * 24 * 60 * 60 * 1000),
    updated_at: new Date()
  }
]);

// ── email_events collection ───────────────────────────────────
db.createCollection('email_events');
db.email_events.createIndex({ "contact_email": 1 });
db.email_events.createIndex({ "event_type": 1 });
db.email_events.createIndex({ "timestamp": -1 });

db.email_events.insertMany([
  {
    contact_email: "rahul.mehta@growthco.com",
    event_type: "sent",
    message_id: "brevo_msg_001",
    timestamp: new Date(Date.now() - 3 * 24 * 60 * 60 * 1000)
  },
  {
    contact_email: "rahul.mehta@growthco.com",
    event_type: "opened",
    message_id: "brevo_msg_001",
    timestamp: new Date(Date.now() - 2 * 24 * 60 * 60 * 1000)
  }
]);

print("✅ MongoDB outreach_pipeline initialized with collections + sample data");

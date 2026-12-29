-- ============================================================
--  MySQL Init Script
--  Runs automatically on first container start
--  Creates: low_score_leads, email_events, weekly_reports
-- ============================================================

USE outreach_pipeline;

-- ── Low-score leads archive ───────────────────────────────────
CREATE TABLE IF NOT EXISTS low_score_leads (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  email        VARCHAR(255) NOT NULL,
  first_name   VARCHAR(100),
  last_name    VARCHAR(100),
  title        VARCHAR(200),
  company      VARCHAR(200),
  employees    INT DEFAULT 0,
  score        INT DEFAULT 0,
  reason       VARCHAR(100) DEFAULT 'below_threshold',
  created_at   DATETIME DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_email (email),
  INDEX idx_score (score),
  INDEX idx_created (created_at)
);

-- ── Email events for analytics ────────────────────────────────
CREATE TABLE IF NOT EXISTS email_events (
  id              INT AUTO_INCREMENT PRIMARY KEY,
  contact_email   VARCHAR(255) NOT NULL,
  event_type      ENUM('sent','opened','clicked','replied','bounced','unsubscribed') NOT NULL,
  message_id      VARCHAR(255),
  sequence_num    INT DEFAULT 1  COMMENT '1=initial, 2=follow-up',
  timestamp       DATETIME DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_email (contact_email),
  INDEX idx_event (event_type),
  INDEX idx_time  (timestamp)
);

-- ── Weekly analytics summary ──────────────────────────────────
CREATE TABLE IF NOT EXISTS weekly_reports (
  id              INT AUTO_INCREMENT PRIMARY KEY,
  week_start      DATE NOT NULL,
  total_fetched   INT DEFAULT 0,
  total_qualified INT DEFAULT 0,
  total_emailed   INT DEFAULT 0,
  total_opened    INT DEFAULT 0,
  total_replied   INT DEFAULT 0,
  total_meetings  INT DEFAULT 0,
  open_rate       DECIMAL(5,2) DEFAULT 0.00,
  reply_rate      DECIMAL(5,2) DEFAULT 0.00,
  meeting_rate    DECIMAL(5,2) DEFAULT 0.00,
  created_at      DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ── CRM sync log ──────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS crm_sync_log (
  id              INT AUTO_INCREMENT PRIMARY KEY,
  contact_email   VARCHAR(255) NOT NULL,
  crm_id          VARCHAR(100),
  crm_platform    VARCHAR(50) DEFAULT 'hubspot',
  sync_status     ENUM('success','failed','skipped') NOT NULL,
  error_message   TEXT,
  synced_at       DATETIME DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_email (contact_email),
  INDEX idx_status (sync_status)
);

-- ── Sample data ───────────────────────────────────────────────
INSERT INTO low_score_leads (email, first_name, last_name, title, company, employees, score, reason)
VALUES
  ('anita.patel@smallbiz.net', 'Anita', 'Patel', 'Marketing Manager', 'SmallBiz Net', 12, 35, 'below_threshold'),
  ('contact@freelancer.com',   'John',  'Doe',   'Freelancer',        'Self',          1, 20, 'below_threshold');

INSERT INTO email_events (contact_email, event_type, message_id, sequence_num)
VALUES
  ('rahul.mehta@growthco.com', 'sent',   'brevo_msg_001', 1),
  ('rahul.mehta@growthco.com', 'opened', 'brevo_msg_001', 1),
  ('priya.sharma@techstartup.io', 'sent', 'brevo_msg_002', 1);

INSERT INTO weekly_reports (week_start, total_fetched, total_qualified, total_emailed, total_opened, open_rate)
VALUES ('2026-03-28', 47, 18, 18, 12, 66.67);

SELECT 'MySQL outreach_pipeline initialized ✅' AS status;

-- Audit logs per specs/security/security.md §7.3
-- Apply after specs/database/schema.sql

CREATE TABLE IF NOT EXISTS audit_logs (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  occurred_at     TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  event_type      TEXT NOT NULL,
  actor_subject   TEXT NOT NULL,
  actor_email     TEXT,
  actor_roles     TEXT[] NOT NULL DEFAULT '{}',
  resource_type   TEXT,
  resource_id     UUID,
  action          TEXT NOT NULL,
  outcome         TEXT NOT NULL,
  http_method     TEXT,
  http_path       TEXT,
  client_ip       INET,
  user_agent      TEXT,
  request_id      UUID,
  metadata        JSONB NOT NULL DEFAULT '{}',

  CONSTRAINT audit_logs_event_type_not_blank CHECK (BTRIM(event_type) <> ''),
  CONSTRAINT audit_logs_actor_subject_not_blank CHECK (BTRIM(actor_subject) <> ''),
  CONSTRAINT audit_logs_action_not_blank CHECK (BTRIM(action) <> ''),
  CONSTRAINT audit_logs_outcome_not_blank CHECK (BTRIM(outcome) <> ''),
  CONSTRAINT audit_logs_outcome_allowed CHECK (outcome IN ('success', 'failure'))
);

CREATE INDEX audit_logs_occurred_at_idx ON audit_logs (occurred_at DESC);
CREATE INDEX audit_logs_event_type_idx ON audit_logs (event_type);
CREATE INDEX audit_logs_actor_subject_idx ON audit_logs (actor_subject);
CREATE INDEX audit_logs_resource_idx ON audit_logs (resource_type, resource_id);

COMMENT ON TABLE audit_logs IS 'Append-only admin audit trail. No application UPDATE/DELETE.';

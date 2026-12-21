-- SecureFlow - PostgreSQL initialization (Tier 3: Database)
-- Runs on first container startup. Creates the application schema.

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(255) UNIQUE NOT NULL,
    email VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS audit_log (
    id SERIAL PRIMARY KEY,
    event_type VARCHAR(100) NOT NULL,
    actor VARCHAR(255),
    details TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

INSERT INTO users (username, email)
VALUES ('demo', 'demo@secureflow.example')
ON CONFLICT (username) DO NOTHING;

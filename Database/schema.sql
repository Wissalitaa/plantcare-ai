-- PlantCare AI — PostgreSQL schema
-- This mirrors the SQLAlchemy models / Alembic migration 0001_initial.
-- You normally do NOT need to run this manually: use `alembic upgrade head`.
-- It is provided as a reference and for manual database bootstrapping.

BEGIN;

CREATE TABLE IF NOT EXISTS users (
    id              SERIAL PRIMARY KEY,
    first_name      VARCHAR(120) NOT NULL,
    last_name       VARCHAR(120) NOT NULL,
    email           VARCHAR(255) NOT NULL UNIQUE,
    hashed_password VARCHAR(255) NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS ix_users_email ON users (email);

CREATE TABLE IF NOT EXISTS diseases (
    id                   SERIAL PRIMARY KEY,
    name                 VARCHAR(255) NOT NULL UNIQUE,
    label                VARCHAR(255),
    description          TEXT DEFAULT '',
    symptoms             TEXT DEFAULT '',
    causes               TEXT DEFAULT '',
    affected_plants      TEXT DEFAULT '',
    chemical_treatment   TEXT DEFAULT '',
    biological_treatment TEXT DEFAULT '',
    prevention           TEXT DEFAULT '',
    severity             VARCHAR(50) DEFAULT 'Modérée'
);
CREATE INDEX IF NOT EXISTS ix_diseases_label ON diseases (label);

CREATE TABLE IF NOT EXISTS disease_occurrences (
    id         SERIAL PRIMARY KEY,
    disease_id INTEGER NOT NULL REFERENCES diseases (id) ON DELETE CASCADE,
    region     VARCHAR(255) NOT NULL,
    latitude   DOUBLE PRECISION NOT NULL,
    longitude  DOUBLE PRECISION NOT NULL,
    frequency  INTEGER NOT NULL DEFAULT 1
);
CREATE INDEX IF NOT EXISTS ix_disease_occurrences_disease_id
    ON disease_occurrences (disease_id);

CREATE TABLE IF NOT EXISTS diagnoses (
    id                    SERIAL PRIMARY KEY,
    user_id               INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
    source                VARCHAR(20) NOT NULL DEFAULT 'image',
    image_path            VARCHAR(512),
    symptoms_text         TEXT,
    disease_name          VARCHAR(255) NOT NULL,
    confidence            DOUBLE PRECISION NOT NULL DEFAULT 0,
    severity              VARCHAR(50) DEFAULT 'Inconnue',
    description           TEXT,
    recommended_treatment TEXT,
    is_healthy            INTEGER NOT NULL DEFAULT 0,
    created_at            TIMESTAMPTZ NOT NULL DEFAULT now()
);
CREATE INDEX IF NOT EXISTS ix_diagnoses_user_id ON diagnoses (user_id);
CREATE INDEX IF NOT EXISTS ix_diagnoses_created_at ON diagnoses (created_at);

COMMIT;

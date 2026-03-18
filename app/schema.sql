CREATE TABLE IF NOT EXISTS studies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    organization TEXT NOT NULL,
    sector TEXT,
    description TEXT,
    scope TEXT,
    assumptions TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS workshop_notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    study_id INTEGER NOT NULL,
    workshop_number INTEGER NOT NULL,
    summary TEXT,
    next_steps TEXT,
    UNIQUE(study_id, workshop_number),
    FOREIGN KEY (study_id) REFERENCES studies(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS business_values (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    study_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    owner TEXT,
    priority TEXT,
    description TEXT,
    FOREIGN KEY (study_id) REFERENCES studies(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS supporting_assets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    study_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    asset_type TEXT,
    business_value_id INTEGER,
    security_baseline TEXT,
    description TEXT,
    FOREIGN KEY (study_id) REFERENCES studies(id) ON DELETE CASCADE,
    FOREIGN KEY (business_value_id) REFERENCES business_values(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS feared_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    study_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    business_value_id INTEGER,
    impact_level TEXT,
    description TEXT,
    rationale TEXT,
    FOREIGN KEY (study_id) REFERENCES studies(id) ON DELETE CASCADE,
    FOREIGN KEY (business_value_id) REFERENCES business_values(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS stakeholders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    study_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    category TEXT,
    dependency_level TEXT,
    description TEXT,
    FOREIGN KEY (study_id) REFERENCES studies(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS threat_sources (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    study_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    category TEXT,
    motivation TEXT,
    resources TEXT,
    description TEXT,
    FOREIGN KEY (study_id) REFERENCES studies(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS risk_source_objectives (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    study_id INTEGER NOT NULL,
    threat_source_id INTEGER,
    target_type TEXT,
    target_name TEXT,
    objective TEXT,
    rationale TEXT,
    FOREIGN KEY (study_id) REFERENCES studies(id) ON DELETE CASCADE,
    FOREIGN KEY (threat_source_id) REFERENCES threat_sources(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS strategic_scenarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    study_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    threat_source_id INTEGER,
    feared_event_id INTEGER,
    likelihood_level TEXT,
    narrative TEXT,
    justification TEXT,
    FOREIGN KEY (study_id) REFERENCES studies(id) ON DELETE CASCADE,
    FOREIGN KEY (threat_source_id) REFERENCES threat_sources(id) ON DELETE SET NULL,
    FOREIGN KEY (feared_event_id) REFERENCES feared_events(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS operational_scenarios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    study_id INTEGER NOT NULL,
    strategic_scenario_id INTEGER,
    title TEXT NOT NULL,
    entry_point TEXT,
    attack_path TEXT,
    impacted_asset_id INTEGER,
    existing_controls TEXT,
    likelihood_level TEXT,
    technical_difficulty TEXT,
    comments TEXT,
    FOREIGN KEY (study_id) REFERENCES studies(id) ON DELETE CASCADE,
    FOREIGN KEY (strategic_scenario_id) REFERENCES strategic_scenarios(id) ON DELETE SET NULL,
    FOREIGN KEY (impacted_asset_id) REFERENCES supporting_assets(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS treatment_plans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    study_id INTEGER NOT NULL,
    operational_scenario_id INTEGER,
    decision TEXT,
    measures TEXT,
    owner TEXT,
    due_date TEXT,
    residual_likelihood TEXT,
    residual_impact TEXT,
    FOREIGN KEY (study_id) REFERENCES studies(id) ON DELETE CASCADE,
    FOREIGN KEY (operational_scenario_id) REFERENCES operational_scenarios(id) ON DELETE SET NULL
);

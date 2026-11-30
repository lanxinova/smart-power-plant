CREATE TABLE chem_rules (
 id VARCHAR(36) PRIMARY KEY, scope TEXT NOT NULL, version INTEGER NOT NULL,
 effective_from DATE NOT NULL, payload TEXT NOT NULL,
 UNIQUE(scope,version), UNIQUE(scope,effective_from)
);
CREATE TABLE chem_samples (
 sample_no VARCHAR(80) PRIMARY KEY, rule_id VARCHAR(36) REFERENCES chem_rules(id) NOT NULL,
 actor TEXT NOT NULL, payload TEXT NOT NULL
);
CREATE TABLE chem_cases (
 sample_no VARCHAR(80) PRIMARY KEY REFERENCES chem_samples(sample_no),
 level INTEGER NOT NULL CHECK(level BETWEEN 1 AND 3), status TEXT NOT NULL,
 revision INTEGER NOT NULL, due_at TEXT NOT NULL, history TEXT NOT NULL
);
CREATE TABLE chem_audit (
 id VARCHAR(36) PRIMARY KEY, occurred_at TEXT NOT NULL, actor TEXT NOT NULL,
 action TEXT NOT NULL, subject TEXT NOT NULL
);

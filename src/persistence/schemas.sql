-- Research runs
CREATE TABLE IF NOT EXISTS research_runs (
    run_id TEXT PRIMARY KEY,
    timestamp TEXT NOT NULL,
    status TEXT NOT NULL,  -- 'running', 'completed', 'failed'
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Source documents
CREATE TABLE IF NOT EXISTS source_documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    name TEXT NOT NULL,
    type TEXT NOT NULL,
    content TEXT NOT NULL,
    timestamp TEXT,
    FOREIGN KEY (run_id) REFERENCES research_runs(run_id)
);

-- Extracted facts
CREATE TABLE IF NOT EXISTS extracted_facts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    fact TEXT NOT NULL,
    source_ref TEXT NOT NULL,
    timestamp TEXT,
    FOREIGN KEY (run_id) REFERENCES research_runs(run_id)
);

-- Audit issues
CREATE TABLE IF NOT EXISTS audit_issues (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    issue TEXT NOT NULL,
    severity TEXT NOT NULL,
    source TEXT NOT NULL,
    FOREIGN KEY (run_id) REFERENCES research_runs(run_id)
);

-- Feature sets
CREATE TABLE IF NOT EXISTS feature_sets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    category TEXT NOT NULL,
    metrics_json TEXT NOT NULL,  -- JSON blob
    calculations_json TEXT,
    missing_inputs_json TEXT,
    FOREIGN KEY (run_id) REFERENCES research_runs(run_id)
);

-- Theses
CREATE TABLE IF NOT EXISTS theses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    generator_type TEXT NOT NULL,
    thesis_text TEXT NOT NULL,
    evidence_json TEXT NOT NULL,
    assumptions_json TEXT NOT NULL,
    falsifiable_signals_json TEXT NOT NULL,
    confidence INTEGER NOT NULL,
    confidence_justification TEXT,
    FOREIGN KEY (run_id) REFERENCES research_runs(run_id)
);

-- Evaluations
CREATE TABLE IF NOT EXISTS evaluations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    thesis_id INTEGER NOT NULL,
    evaluator_type TEXT NOT NULL,
    findings_json TEXT NOT NULL,
    confidence INTEGER,
    FOREIGN KEY (run_id) REFERENCES research_runs(run_id),
    FOREIGN KEY (thesis_id) REFERENCES theses(id)
);

-- Judge scores
CREATE TABLE IF NOT EXISTS judge_scores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT NOT NULL,
    analysis_id TEXT NOT NULL,  -- References thesis or evaluation
    evidence_grounding INTEGER NOT NULL,
    evidence_grounding_justification TEXT,
    assumption_clarity INTEGER NOT NULL,
    assumption_clarity_justification TEXT,
    falsifiability INTEGER NOT NULL,
    falsifiability_justification TEXT,
    logical_coherence INTEGER NOT NULL,
    logical_coherence_justification TEXT,
    uncertainty_handling INTEGER NOT NULL,
    uncertainty_handling_justification TEXT,
    overall_score INTEGER NOT NULL,
    improvement_request TEXT,
    FOREIGN KEY (run_id) REFERENCES research_runs(run_id)
);

-- Final decisions
CREATE TABLE IF NOT EXISTS decisions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    run_id TEXT UNIQUE NOT NULL,
    decision TEXT NOT NULL,  -- 'PROCEED', 'HOLD', 'REJECT'
    mean_scores_json TEXT NOT NULL,
    disagreement_metrics_json TEXT NOT NULL,
    minority_alerts_json TEXT,
    conditions_json TEXT,
    next_steps_json TEXT,
    rationale TEXT NOT NULL,
    FOREIGN KEY (run_id) REFERENCES research_runs(run_id)
);

-- Indexes for common queries
CREATE INDEX IF NOT EXISTS idx_run_id ON source_documents(run_id);
CREATE INDEX IF NOT EXISTS idx_thesis_run ON theses(run_id);
CREATE INDEX IF NOT EXISTS idx_eval_thesis ON evaluations(thesis_id);
CREATE INDEX IF NOT EXISTS idx_judge_run ON judge_scores(run_id);

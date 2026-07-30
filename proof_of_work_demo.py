"""
Proof-of-Work Log — a minimal working sketch of the record structure
described in Charbel Safadi's AIOS launch post ("Why Agentic AI Needs
Proof Built In").

The post names exactly what a governed agentic work record needs to
capture: what was requested, what context was used, what authority
applied, which agent/model acted, what controls triggered, where a
human reviewed the work, what it cost, and what evidence remains.

This is a tiny, runnable version of that idea, not a claim to know
how AIOS is actually built, just a demonstration that the underlying
data model is buildable and testable in an afternoon.
"""

import sqlite3
import json
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from uuid import uuid4


@dataclass
class ProofOfWorkRecord:
    record_id: str
    requested_at: str
    request: str                # what was asked for
    context_used: str           # what data/knowledge the agent drew on
    authority: str               # what permission scope applied
    agent_id: str                # which agent acted
    model_used: str              # which underlying model acted
    controls_triggered: list     # guardrails/policies hit during execution
    human_review_point: str      # where, if anywhere, a human checked in
    outcome: str                 # what actually changed
    cost_usd: float              # cost attributable to this unit of work
    evidence_ref: str            # pointer to the artifact/log proving it happened


def new_record(request, context_used, authority, agent_id, model_used,
               controls_triggered, human_review_point, outcome,
               cost_usd, evidence_ref):
    return ProofOfWorkRecord(
        record_id=str(uuid4()),
        requested_at=datetime.now(timezone.utc).isoformat(),
        request=request,
        context_used=context_used,
        authority=authority,
        agent_id=agent_id,
        model_used=model_used,
        controls_triggered=controls_triggered,
        human_review_point=human_review_point,
        outcome=outcome,
        cost_usd=cost_usd,
        evidence_ref=evidence_ref,
    )


def init_db(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS proof_of_work (
            record_id TEXT PRIMARY KEY,
            requested_at TEXT,
            request TEXT,
            context_used TEXT,
            authority TEXT,
            agent_id TEXT,
            model_used TEXT,
            controls_triggered TEXT,
            human_review_point TEXT,
            outcome TEXT,
            cost_usd REAL,
            evidence_ref TEXT
        )
    """)


def log_record(conn, record: ProofOfWorkRecord):
    row = asdict(record)
    row["controls_triggered"] = json.dumps(row["controls_triggered"])
    conn.execute("""
        INSERT INTO proof_of_work VALUES
        (:record_id, :requested_at, :request, :context_used, :authority,
         :agent_id, :model_used, :controls_triggered, :human_review_point,
         :outcome, :cost_usd, :evidence_ref)
    """, row)
    conn.commit()


def audit_trail_for(conn, agent_id):
    """Reconstructs a governed, queryable audit trail for one agent,
    the kind of question a regulator or internal auditor would ask."""
    cur = conn.execute(
        "SELECT requested_at, request, outcome, cost_usd, human_review_point "
        "FROM proof_of_work WHERE agent_id = ? ORDER BY requested_at",
        (agent_id,)
    )
    return cur.fetchall()


if __name__ == "__main__":
    conn = sqlite3.connect(":memory:")
    init_db(conn)

    # Example: an agent processing a loan document exception in a bank workflow
    record = new_record(
        request="Flag and summarize discrepancies in uploaded loan document",
        context_used="Document text (OCR), applicant record, policy doc v3.2",
        authority="read-only: applicant record; write: exception queue",
        agent_id="doc-exception-agent-01",
        model_used="internal-classifier-v2",
        controls_triggered=["PII redaction", "policy version check"],
        human_review_point="Underwriter reviewed flagged exception before queue exit",
        outcome="Exception routed to underwriter queue with 3 flagged fields",
        cost_usd=0.014,
        evidence_ref="s3://audit-log/doc-exception-agent-01/run-88213",
    )

    log_record(conn, record)

    print("Governed audit trail for doc-exception-agent-01:\n")
    for row in audit_trail_for(conn, "doc-exception-agent-01"):
        print(row)

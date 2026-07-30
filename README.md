# Agent Proof-of-Work Demo

A small, working sketch of a "proof of work" record for agentic AI, the idea that every AI agent action in a regulated environment should carry a structured record of what was requested, what context was used, what authority applied, which agent and model acted, what controls were triggered, where a human reviewed the work, what it cost, and what evidence remains.

This idea was laid out clearly in [Charbel Safadi's post on Zafin AIOS](https://zafin.com/aios/insights/blogs/agentic-ai-governance-proof/), *"Why Agentic AI Needs Proof Built In."* The post describes the concept well but stays at the conceptual level. This repo is a small attempt to show what that record could actually look like as data, and how it could be queried the way a regulator or internal auditor would need to.

## What it does

- Defines a `ProofOfWorkRecord` structure covering the fields named in the post: request, context used, authority, agent, model, controls triggered, human review point, outcome, cost, and evidence reference.
- Logs a record into a lightweight SQLite database.
- Reconstructs a full, queryable audit trail for a given agent with a single query.

## Example

The script logs one example: an AI agent reviewing a loan document, flagging discrepancies, routing the exception to a human underwriter, and recording the cost and evidence of that action. Running it prints the reconstructed audit trail for that agent.

```
Governed audit trail for doc-exception-agent-01:

('2026-07-30T18:54:06+00:00', 'Flag and summarize discrepancies in uploaded loan document',
 'Exception routed to underwriter queue with 3 flagged fields', 0.014,
 'Underwriter reviewed flagged exception before queue exit')
```

## Running it

```
python3 proof_of_work_demo.py
```

No dependencies beyond the Python standard library.

## Why this exists

This isn't a claim to know how AIOS is actually built. It's a small, honest demonstration that the underlying data model behind "proof of work" is buildable and testable quickly, and a way to think through the shape of the problem before a first conversation.

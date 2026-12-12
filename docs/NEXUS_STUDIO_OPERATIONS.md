# NEXUS Studio operational exchange

Studio keeps the private SQLite ledger as the source of truth for owner decisions. A bounded background worker projects its sanitized current state to the `studio-state` branch at `operational/studio-state.json`; it never writes to `main` or Drive. Catalog receipts are split into immutable, content-addressed shards under `operational/receipts/`; the state file lists each shard path, SHA-256 and record count. This keeps individual GitHub uploads small and lets agents verify receipt sets before reading the current projection.

## What is published

- Exact review decisions and project observations, without the local principal field.
- All non-test correction requests and their complete project comments, grouped only when resource ID, revision, SHA and request type match.
- Specialist status events, exact source-to-candidate links, delivery records and their separate publication, QA, approval and integration states.
- Catalog resource receipts (logical relative paths, hashes, source, version, dimensions, status, and linked PR), synchronization/reconciliation summaries, deployed/source build IDs and validation evidence.
- A GitHub Issue per correction group. The issue body retains the original request IDs/comments, responsible RB proposal, resource revision/SHA and acceptance gates. Creating an Issue records a dispatch; it does not mean the specialist received or started it.

Personal principals, email addresses, session UUIDs, common credential patterns, database files, Drive object IDs, absolute server paths and network configuration are excluded or redacted. Drive access remains read-only. Binaries remain in Drive/private server storage.

## Agent handoff

Read `https://github.com/harrysxavio/nexus01/tree/studio-state/operational` and the linked correction Issue before acting. Confirm actual receipt by commenting `NEXUS-STATUS: assigned` and `NEXUS-RESPONSIBLE: RB08` (use the responsible RB shown in that issue); use `in_progress`, `blocked`, or `ready_for_review` only when supported by evidence. A ready comment must also include `NEXUS-ASSET-ID`, `NEXUS-REVISION`, `NEXUS-SHA256`, and `NEXUS-EVIDENCE` lines. Studio imports those explicit comments once, checks exact catalog identity for a new revision, and never treats an Issue closure as owner approval. The owner decision remains tied to the exact artifact in SQLite.

GitHub publishing uses the existing user-scoped `gh` authentication from the Studio service account with fixed API paths and payloads. No token is passed through an HTTP request or logged. The SQLite outbox has unique event keys, exponential retry, a periodic reconciliation pass, and visible last-publication/error status on Studio Home. Retrying a publication updates the same state file and finds correction Issues by a stable marker before creating one.

Code changes remain ordinary reviewable PRs. This exchange does not merge PRs, promote art, change campaign state, or modify the Studio service configuration.

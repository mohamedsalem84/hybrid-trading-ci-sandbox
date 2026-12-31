# Phase 21: public-to-private integration gap and acceptance matrix

Status: REVIEWED, NOT APPROVED FOR TRADING. Based on private draft PR #16 and open Issue #17 plus private ADR-0018. This public document intentionally contains only high-level interfaces and requirements, no private implementation or secrets.

## Evidence inventory
- Public Phases 17-20 exercise synthetic quote signing and key-ID policy, SQLite durable single-use replay, order/ledger/risk field matching and a composed fixture-only gate.
- The Phase 20 boolean is NOT an approval, uses a public HMAC fixture and caller-supplied synthetic risk/ledger state, and does not establish a real issuer or provider identity.
- The private source remains authoritative; public tests do not execute it. Exhausted private Actions allowance does not prove test failure.

## Acceptance criteria and unresolved gaps

| Boundary | Public test evidence | Required independent private evidence | Status |
| --- | --- | --- | --- |
| Quote source identity | Fixture provider ID and HMAC | Verified provider ownership, documented trust onboarding, pinned verifier identity and protected keys | BLOCKED |
| Quote content | Synthetic canonical envelope and tamper checks | Authenticated immutable quote ID, instrument, observed timestamp, source, freshness and replay validation | BLOCKED |
| Ledger issuer | Fixture ledger_version equality | Independently authenticated reconciled ledger issuer and durable protected anchor | BLOCKED |
| Risk and order | Fixture exact-field match | Private risk-engine decision bound to exact order, quote ID, ledger version and risk limits | BLOCKED |
| Replay and atomicity | Local SQLite single-use tests | One durable private transaction covering claim, risk, settlement and halt; crash/restart/concurrency adversarial proof | BLOCKED |
| Operator safety | Halt boolean in fixture | Authenticated operator resume, durable kill-switch transitions and emergency exit policy | BLOCKED |
| CI and review | Public CI success | Run private-equivalent tests on private code with verifiable logs and independent security signoff | BLOCKED |

## Required test matrix before considering any paper approval
1. Forged, missing, stale, future, duplicate, cross-asset, wrong-key and altered quote receipts must fail closed.
2. Caller-controlled SQLite rows and forged ledger snapshots must never grant approvals.
3. Any order, risk decision, quote ID or ledger version mismatch must fail closed.
4. Parallel consumers, crashes, restart and halt/claim races must never double-consume evidence or settle while halted.
5. Revoked verifier/provider identity and operator resume without authentication must fail closed.
6. An independent reviewer must verify logs, provenance, key custody, and transaction boundaries on private Python code.

## Explicit stop conditions
Keep private PR #16 Draft and Issue #17 open. Keep `issue_trusted_approval`, `GuardedPaperExecutor.submit`, `PaperBroker._submit_authorized`, paper settlement and live trading disabled. Do not transplant public fixture acceptance logic into production.

## Next evidence-producing task
Define a real quote provider trust-onboarding and verifier-key ownership procedure privately, with a testable signed receipt schema and key revocation proof. No provider has yet been authenticated in these public tests.

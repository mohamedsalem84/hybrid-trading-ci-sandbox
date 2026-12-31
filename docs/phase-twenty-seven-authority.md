# Phase 27: synthetic third-boundary authority for dual rollback

A process-held monotonic authority floor is separate from the SQLite trust DB and JSON witness. Twelve Python tests demonstrate that rolling back both files while leaving the authority process untouched is rejected; they also test single-file rollback, missing authority/witness, rotation, revoked keys, unanchored changes and loss of the authority floor after process restart.

## Hard limitations

- FixtureAuthority is IN MEMORY, not durable, independent, remote or cryptographically authenticated. If it restarts, the floor is lost. This is a deliberately fail-closed simulation, not a production witness.
- The model does NOT protect against coordinated compromise/rollback of all three boundaries, and does not implement atomic distributed witness updates or signed receipts.
- This test does not establish real provider identity, verifier key custody, ledger provenance, private Python integration, or readiness for trading.
- Keep private PR #16 Draft, Issue #17 open, and paper/live trading disabled.
- Future proof requires an independently controlled durable monotonic authority with authenticated writes, crash/restart consistency and adversarial recovery tests.

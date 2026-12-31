# Phase 26: synthetic witness outside SQLite

This test-only model stores a trust epoch in a separate JSON file and requires an exact match with the SQLite trust epoch before permitting an active key. Twelve Python tests include replacing the SQLite file with an old copy while leaving the witness untouched, missing/corrupt/stale witness, revocation, rotation, restart and fail-closed behavior.

## Critical security limits

- The witness is a local writable file, NOT independently authenticated, append-only, remote, or tamper-resistant. An attacker who can roll back both files defeats this model.
- `FixtureWitness.advance` is not a multi-process atomic compare-and-swap, and concurrent witness writers are not modeled.
- The separate file demonstrates a boundary for tests only; it is not production key custody or an independent authority.
- There is no real provider/verifier identity, protected signing key, authenticated ledger or private Python integration. No paper/live trading or settlement is enabled.
- Keep private PR #16 Draft and Issue #17 open. Future acceptance requires an independently controlled witness with authenticated monotonic updates and adversarial dual-rollback tests.

# Phase 6: Synthetic durable trust contracts

This public sandbox uses **synthetic data only** and has no credentials, production authority, trading calls, or deployment.

Run locally: `node --test test/phase-six-durable-trust.test.mjs`.

Seven checks cover nonce replay after reloading a persisted file, ledger rollback against a separate local witness file, key revocation after reload, missing witness, tampering, disabled trading after recovery, and malformed persisted state.

**Limitations:** Both files are under the same local administrator and can be replaced together. The test does not establish independently protected storage, atomic cross-process concurrency, secure signing-key custody, actual restart across machines, or production recovery authorization. It is not a production security approval. The original private repository is untouched.

# Phase 7: independent signed witness contracts (synthetic)

This isolated test suite addresses the Phase 6 limitation: a local ledger and local witness can both be modified by the same attacker. It checks Ed25519-signed checkpoints with a verification key outside attacker-controlled records and a trusted monotonic version floor. It also asserts trading remains disabled.

## Threat model and limits
- Attacker can edit the ledger, checkpoint and signature stored in the untrusted domain, but cannot access the signing private key, replace the pinned verification public key or reset the trusted monotonic floor.
- The suite is synthetic and uses in-memory keys and a simulated external trust boundary. It does **not** implement a remote witness, durable monotonic storage, key custody, crash-safe multi-file transactions or real trading authorization.
- Compromise of the signing key or trusted version floor is out of scope. Concurrent writers, witness outages, recovery after loss of the external anchor, and integration with the primary project remain unverified.
- No broker credentials, network calls, market prices or orders are used.

## Acceptance
Run `node --test test/phase-seven-independent-witness.test.mjs`. All eight tests must pass, and the GitHub Actions check must succeed before review or merge. Keep paper and live trading disabled.

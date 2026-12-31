# Phase 5: ephemeral Ed25519 digital signature contracts

Scope: a public-safe, standalone Node.js fixture using actual Ed25519 signing and verification with keys generated in memory on each test run. No private keys are committed, exported or shared. It tests valid signature, forgery, unknown and revoked keys, key rotation, portfolio/environment binding, tampering, missing signature, wrong challenge and in-process replay.

## Limitations
- All identities, payloads and keys are synthetic; key custody and revocation are in-memory only.
- The consumed challenge Set is not durable or independently administered. Replay protection across full replacement is not proven.
- No real authority, authenticated network service, protected monotonic head, independent review, production approval, deployment or trading.
- Passing GitHub Actions does not authorize the private Hybrid Trading Lab PR #16 to merge or enable paper/live trading.

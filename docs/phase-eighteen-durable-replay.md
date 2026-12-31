# Phase 18: synthetic durable replay and key lifecycle

Scope: a stdlib SQLite single-use evidence ID registry using `BEGIN IMMEDIATE` and a simulated active/revoked key-ID policy. Tests cover persistence across reopened connections, parallel consumers, invalid digests, unknown/revoked keys, distinct roles, missing synthetic proof flags and halt behavior.

## Hard limitations

- All inputs are synthetic; proof flags are caller supplied and are NOT cryptographic verification.
- The sample key policy contains identifiers only; it does not validate provider ownership, certificate chains, signatures or secret custody.
- `synthetic_gate` returns a test boolean, not a trading approval. No broker or trading execution integration exists.
- SQLite replay tracking is local to one database; distributed replay prevention and tamper-resistant custody remain unproven.
- No private project code, real credentials, live quotes or production signing keys belong in this public repository.
- Private PR #16 remains Draft; Issue #17 remains open pending genuine provenance and integration evidence.

## Next private integration requirements

Authenticate real provider key ownership, verify quote signatures against pinned provider identity, protect verifier keys, bind authenticated quote to portfolio version and risk decision, then independently test fail-closed behavior. Paper and live trading remain disabled.

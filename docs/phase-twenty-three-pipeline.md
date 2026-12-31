# Phase 23: synthetic receipt digest, replay and risk boundary

This test-only pipeline composes the Phase 22 receipt schema and fixture signature, a SHA-256 digest of a synthetic payload, strict instrument/price matching, fixture risk/ledger-version checks, and Phase 18 durable SQLite single-use receipt IDs. Thirteen Python tests exercise replay after restart, parallel single winner, payload and receipt tampering, revoked/unknown keys, halt, denied risk, mismatched order/ledger, stale receipt and bad signature.

## Not production proof

- The provider key and trust registry are public synthetic fixtures, not authenticated provider ownership or protected verifier custody.
- The payload is synthetic and not authenticated market data. SHA-256 binding proves only fixture consistency, not real origin.
- The risk and ledger dictionaries are caller-supplied; no private ledger issuer or risk engine is authenticated.
- The SQLite replay registry is local and the test boolean is not an approval or atomic settlement transaction.
- Private PR #16 remains Draft, Issue #17 open, and paper/live trading disabled. Never copy private code, keys or real quotes to the public sandbox.

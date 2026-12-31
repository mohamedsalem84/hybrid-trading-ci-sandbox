# Phase 20: composed synthetic fail-closed boundary

This test-only adapter composes Phase 19 synthetic HMAC quote/order/ledger/risk checks with Phase 18 durable SQLite evidence replay prevention and a synthetic key-ID policy. Ten Python tests cover first-use success, replay after restart, concurrent single winner, halt, tampering, revoked provider/verifier, wrong ledger, denied risk and unknown provider key.

## Scope limits

- The fixture secret is public; no real price provider identity or signature trust is proven.
- The synthetic verifier ID is policy-only; there is no independent verifier signature.
- No real authenticated ledger, production risk engine, private Python integration, or broker execution is used.
- The SQLite registry is a local test database, not a distributed trusted replay service.
- The test boolean is not a paper-trading authorization. Trading stays disabled.
- This does not close private Issue #17 or make Draft PR #16 ready to merge.

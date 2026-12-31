# Phase 33: authenticated independent floor response contract (synthetic)

The test fixture models a trust-floor issuer, a request nonce, an epoch, and an HMAC response. The inspector verifies the issuer label, exact nonce, signature, epoch, and consistency of three local stores. Missing, invalid, mismatched and stale evidence is rejected without repair.

This is NOT an independent service: issuer and HMAC key are hardcoded fixture values inside the public test. The nonce is fixed in the fixture, not a production challenge generator. HMAC cannot establish the identity of a real provider, nor protect against an attacker who controls the fixture key or issuer. No actual network outage, secure key management, authenticated remote monotonic storage, power-loss durability, or private Python integration is proven. Paper and live trading, and trusted approvals, remain disabled. Private PR #16 remains Draft and Issue #17 remains open.

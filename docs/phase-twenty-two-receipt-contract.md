# Phase 22: synthetic signed quote receipt and key lifecycle

The public contract requires an exact receipt schema with `schema_version`, `receipt_id`, `provider_id`, `key_id`, `instrument`, `observed_at`, `price`, `content_digest`. Tests exercise fixture-only HMAC signature verification, unknown/revoked key denial, stale/future receipt rejection, tampering, invalid price and schema strictness.

## Important limitations and private acceptance gates

- The HMAC key is deliberately a public fixture and does NOT authenticate a real provider, prove key ownership or offer production signature security.
- The digest is a format-checked placeholder, not a verified digest of a real upstream market-data payload.
- The synthetic trust map is caller-supplied, not independently verified or protected.
- Replay protection is NOT integrated into this standalone receipt contract; Phase 18/20 cover only synthetic local replay fixtures.
- Real trust onboarding must verify provider legal/technical identity, authorized signing key, rotation/revocation process, verifier key custody, instrument mapping, immutable content binding and audit logs privately.
- The result is test-only and is never a paper or live trading approval. Private Issue #17 remains open, PR #16 Draft, and all trading disabled.

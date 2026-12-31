# Phase 24: synthetic provider and verifier key lifecycle

The public fixture models separate provider/verifier key-ID registries, explicit revocation, one-way key-ID retirement, rotation to a new provider key ID and fail-closed receipt verification. Twelve Python tests cover revoked and unknown keys, rotation, role separation, halt and invalid signatures.

## Important limitations

- FixtureTrustRegistry is in-memory and caller-controlled; it is NOT a protected or durable production trust store.
- `verifier_attested=True` is a synthetic flag, not an independently verified verifier signature or identity.
- Public HMAC fixture keys are NOT real provider or verifier credentials.
- This contract does not authenticate provider ownership, validate live quote origin, or bind trusted ledger/risk/atomic settlement in the private Python implementation.
- Keep private PR #16 Draft, Issue #17 open, and paper/live trading disabled. Never transfer private secrets to public CI.

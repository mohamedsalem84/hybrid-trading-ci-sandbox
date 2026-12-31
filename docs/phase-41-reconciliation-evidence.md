# Phase 41: synthetic reconciliation evidence

The previous phase demonstrated a non-atomic gap after recovery nonce consumption but before restored SQLite publication. This phase tests a **reconciliation-only** evidence contract: explicit fixture issuer, trust reference, epoch floor, nonce, key ID, purpose, and HMAC integrity. A separate SQLite registry records consumed evidence and rejects replay after reopening.

## Limitations
- All identities and the HMAC key are PUBLIC fixtures. This does not authenticate an independent operator or establish real trust.
- The registry is locally rollbackable. There is no externally anchored monotonic nonce record.
- No actual repair, operator review workflow, two-store atomic commit, power-loss guarantee, or private Python integration is implemented.
- Reconciliation evidence is not a trading approval. Paper and live trading remain disabled.

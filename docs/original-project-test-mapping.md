# Public CI to private Hybrid Trading Lab mapping

This is a public, sanitized tracking document. It contains no private source code, credentials, production data or history. The private repository is authoritative. Public synthetic Node.js tests do NOT execute private Python code and cannot certify integration.

| Public synthetic suite | Private blocker it informs | Evidence status | Remaining gate |
|---|---|---|---|
| phase-three-security, phase-four-security | rollback, replay, concurrent recovery | synthetic contracts only | Python integration and durable transaction tests |
| phase-five-signatures | signer identity, key rotation, replay | synthetic contracts only | independently controlled signer, custody and revocation |
| phase-six-durable-trust | persistence, missing/corrupt witness | synthetic local-file fixture | independent durable witness and crash recovery |
| phase-seven-independent-witness | signed checkpoint, trusted monotonic floor | simulated external trust boundary | real independent anchor and key custody |
| phase-eight-portfolio-integrity | ledger tampering, ordering, duplicate IDs | synthetic accounting fixture | authenticated reconciled ledger issuer and atomic settlement |
| phase-nine-market-data | quote quality and cross-source mismatch | synthetic OHLCV only | authenticated asset-specific real provider provenance, quote receipt, and policy |

## Primary blockers
- Private PR #16 remains draft; Issue #17 remains open. `ExternalQuoteProvenance.verify` deliberately raises `PROVIDER_AUTHENTICATION_NOT_DEPLOYED`.
- The primary project is multi-asset, not EGX-specific. No EGX integration is required.
- No paper or live execution is authorized. Never enable `issue_trusted_approval`, `GuardedPaperExecutor.submit`, or `PaperBroker._submit_authorized` from synthetic CI results.
- GitHub Actions failures in the private repository require billing/runner diagnostics; a failure badge alone is not evidence of a failing unit assertion.

## Next acceptance gates
1. Public Python contract fixture that reproduces the *interface* of the fail-closed provenance boundary without copying private code, with negative adversarial tests.
2. Independently authenticated provider adapter and verifiable source receipts in the private project, with protected verifier keys and replay protection.
3. Atomic binding of verified quote, reconciled ledger version, risk decision, exact order and one-time approval; fail-closed crash/concurrency tests.
4. Private Python CI or equivalent isolated test evidence and independent security review before any merge or paper execution.

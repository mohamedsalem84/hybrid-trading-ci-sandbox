# Phase 10: EGX provenance gate, synthetic only

The 10 CI tests here are contract tests on synthetic evidence. The booleans `licenseReviewed`, `sourceIdentityVerified`, and `independentlyAudited` are supplied fixture claims, not independently verified facts; a production system must not accept arbitrary user-controlled booleans as proof. The test hashes are not digital signatures. Exact raw-file equality is intentionally strict for synthetic fixtures and not a production reconciliation policy.

## External evidence required before any real-source claim
1. Capture source URLs, license terms and rights to store/redistribute each feed.
2. Establish original upstream identities, independently, including whether two resellers share the same EGX feed.
3. Acquire actual dated OHLCV files with cryptographic digests and audit timestamps; do not fabricate missing observations.
4. Normalize identifiers, currency, session timezone, corporate actions, volumes and adjustment policy; compare using documented tolerances and exceptions.
5. Record provenance in a protected independent store with reviewer sign-off, not a mutable boolean in a CSV.
6. Keep paper and live trading disabled until independent verification and primary-project integration pass.

Potential sources for evaluation (not integrated or approved): official Egyptian Exchange historical stocks data https://<scrubbed-url-domain>/en/StocksData.aspx and ICE EGX catalog https://<scrubbed-url-domain>/fixed-income-data-services/catalog/egyptian-exchange-egx . The official site is a reference point; ICE describes historical and end-of-day offerings. Access, licensing, cost, and actual independence must be verified separately.

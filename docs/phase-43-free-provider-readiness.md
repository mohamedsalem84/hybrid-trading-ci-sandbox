# Phase 43: free-provider monitoring readiness, offline

Source docs (public, no secrets):
- CoinGecko Demo: https://<scrubbed-url-domain>/demo/reference/authentication (Demo API, `x-cg-demo-api-key`, private backend storage recommended).
- MetalCharts: https://<scrubbed-url-domain>/docs (unauthenticated `/v1/gold`; free plan limited to 200 requests/month for keyed endpoints, attribution obligations).

Eleven independent offline fixture tests validate price, timestamp, instrument/currency, stale flag and raw digest; receipts always remain `UNAUTHENTICATED_READ_ONLY`. These fixtures are illustrative and are NOT private parser integration, actual network tests, authenticated provider origin, verified signing keys, ledger reconciliation, or permission to trade. No API keys, network calls, or private code are included. No paid services. Paper/live trading disabled.

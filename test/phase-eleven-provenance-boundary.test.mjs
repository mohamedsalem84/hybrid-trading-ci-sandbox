import test from 'node:test';
import assert from 'node:assert/strict';
// Public contract model only: NOT private Python code, NOT a provider adapter.
// This boundary must fail closed until independently authenticated provider ingestion exists.
function verifyExternalProvenance(_record, _instrument, _observedAt) {
  throw new Error('PROVIDER_AUTHENTICATION_NOT_DEPLOYED');
}
const records = [null, {}, { trusted: true }, { verified: true }, { provider_authenticated: true }, { source: 'provider', price: 100 }, { signature_valid: true, price: 100 }, { price: -1 }, { price: Number.NaN }, { instrument: 'BTC/USD', observed_at: '2099-01-01T00:00:00Z' }];
for (const [index, record] of records.entries()) {
  test(`untrusted record ${index} cannot self-authenticate`, () => {
    assert.throws(() => verifyExternalProvenance(record, 'BTC/USD', '2026-12-31T00:00:00Z'), /PROVIDER_AUTHENTICATION_NOT_DEPLOYED/);
  });
}
test('repeated attempts cannot turn denial into authorization', () => {
  for (let i = 0; i < 3; i++) assert.throws(() => verifyExternalProvenance({ verified: true }, 'XAU/USD', null), /PROVIDER_AUTHENTICATION_NOT_DEPLOYED/);
});

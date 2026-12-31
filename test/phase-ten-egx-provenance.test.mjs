import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
// All data below are synthetic. This gate does not claim independent real-world source verification.
const hash = x => createHash('sha256').update(x).digest('hex');
const payload = 'symbol,date,open,high,low,close,volume\nTEST.EGX,2026-12-30,100,105,98,102,1000\n';
function evidence(provider, upstream, content = payload) {
  return { provider, upstream, market: 'EGX', symbol: 'TEST.EGX', session: '2026-12-30', capturedAt: '2026-12-31T08:00:00Z', raw: content, sha256: hash(content), licenseReviewed: true, sourceIdentityVerified: true, independentlyAudited: true };
}
function verifyEvidence(a, b) {
  for (const e of [a, b]) {
    if (!e || !e.raw || !e.sha256 || hash(e.raw) !== e.sha256) throw Error('missing or altered evidence');
    if (!e.licenseReviewed || !e.sourceIdentityVerified || !e.independentlyAudited) throw Error('unverified provenance');
    if (e.market !== 'EGX' || !e.symbol || !e.session || !Number.isFinite(Date.parse(e.capturedAt))) throw Error('invalid metadata');
  }
  if (a.provider === b.provider || a.upstream === b.upstream || !a.upstream || !b.upstream) throw Error('shared upstream');
  if (a.symbol !== b.symbol || a.session !== b.session) throw Error('mismatched session');
  if (a.raw !== b.raw) throw Error('unreconciled data');
  return { evidenceAccepted: true, tradingEnabled: false };
}
test('synthetic complete evidence passes but trading remains disabled', () => {
  assert.deepEqual(verifyEvidence(evidence('A', 'feed-A'), evidence('B', 'feed-B')), { evidenceAccepted: true, tradingEnabled: false });
});
test('missing second evidence fails closed', () => { assert.throws(() => verifyEvidence(evidence('A', 'feed-A'), null), /missing/); });
test('modified raw evidence fails checksum', () => {
  const b = evidence('B', 'feed-B'); b.raw += 'modified';
  assert.throws(() => verifyEvidence(evidence('A', 'feed-A'), b), /altered/);
});
test('unverified identity fails closed', () => {
  const b = evidence('B', 'feed-B'); b.sourceIdentityVerified = false;
  assert.throws(() => verifyEvidence(evidence('A', 'feed-A'), b), /provenance/);
});
test('unreviewed licensing fails closed', () => {
  const b = evidence('B', 'feed-B'); b.licenseReviewed = false;
  assert.throws(() => verifyEvidence(evidence('A', 'feed-A'), b), /provenance/);
});
test('unverified independence fails closed', () => {
  const b = evidence('B', 'feed-B'); b.independentlyAudited = false;
  assert.throws(() => verifyEvidence(evidence('A', 'feed-A'), b), /provenance/);
});
test('same upstream fails closed', () => {
  assert.throws(() => verifyEvidence(evidence('A', 'feed-A'), evidence('B', 'feed-A')), /shared upstream/);
});
test('different sessions fail closed', () => {
  const b = evidence('B', 'feed-B'); b.session = '2026-12-29';
  assert.throws(() => verifyEvidence(evidence('A', 'feed-A'), b), /mismatched/);
});
test('disagreeing payloads fail closed', () => {
  assert.throws(() => verifyEvidence(evidence('A', 'feed-A'), evidence('B', 'feed-B', payload.replace('102', '103'))), /unreconciled/);
});
test('no provenance claim can be inferred from matching labels alone', () => {
  const b = evidence('B', 'feed-B'); delete b.independentlyAudited;
  assert.throws(() => verifyEvidence(evidence('A', 'feed-A'), b), /provenance/);
});

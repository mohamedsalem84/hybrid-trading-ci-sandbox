import test from 'node:test';
import assert from 'node:assert/strict';

// Entirely synthetic, in-memory fixture; NOT a durable or independent authority.
const HOLD = 'HOLD';
class SyntheticRegistry {
  constructor() { this.head = { revision: 20, digest: 'synthetic-head-20' }; this.used = new Set(); this.available = true; this.locked = false; this.trusted = true; }
  async claim(id, revision = 20, digest = 'synthetic-head-20') {
    if (!this.available || !this.trusted || revision !== this.head.revision || digest !== this.head.digest || this.used.has(id)) return HOLD;
    // Synchronous uniqueness claim before any async work: single-process simulation only.
    this.used.add(id);
    await Promise.resolve();
    return 'READ_ONLY_CLAIMED';
  }
  restore(snapshot) {
    if (!this.available || !this.trusted || !snapshot || snapshot.head.revision !== this.head.revision || snapshot.head.digest !== this.head.digest) return HOLD;
    return 'SYNTHETIC_SNAPSHOT_MATCH';
  }
  update(revision, digest, simulateLostResponse = false) {
    if (!this.available || !this.trusted || revision !== this.head.revision + 1 || !digest) return HOLD;
    this.head = { revision, digest };
    if (simulateLostResponse) return 'UNKNOWN_HOLD';
    return 'SYNTHETIC_UPDATED';
  }
  recover({ independentHeadVerified, twoReviewers, continuityVerified, autoReset }) {
    if (autoReset || !independentHeadVerified || !twoReviewers || !continuityVerified) return HOLD;
    // Review eligibility only; no trust reset and no trading approval.
    return 'READ_ONLY_REVIEW_ELIGIBLE';
  }
}
test('16 concurrent claims accept exactly one in synthetic single process', async () => {
  const registry = new SyntheticRegistry();
  const results = await Promise.all(Array.from({ length: 16 }, () => registry.claim('same-nonce')));
  assert.equal(results.filter(x => x === 'READ_ONLY_CLAIMED').length, 1);
  assert.equal(results.filter(x => x === HOLD).length, 15);
});
test('restart with preserved state rejects replay', async () => {
  const first = new SyntheticRegistry();
  assert.equal(await first.claim('used-nonce'), 'READ_ONLY_CLAIMED');
  const restarted = new SyntheticRegistry(); restarted.used = new Set(first.used); restarted.head = { ...first.head };
  assert.equal(await restarted.claim('used-nonce'), HOLD);
});
test('full registry replacement exposes unresolved trust gap and stays blocked when untrusted', async () => {
  const replaced = new SyntheticRegistry(); replaced.trusted = false;
  assert.equal(await replaced.claim('previously-used'), HOLD);
});
test('old snapshot rejected against current retained head', () => {
  const registry = new SyntheticRegistry();
  registry.update(21, 'synthetic-head-21');
  assert.equal(registry.restore({ head: { revision: 20, digest: 'synthetic-head-20' } }), HOLD);
});
test('outage blocks update and verification', async () => {
  const registry = new SyntheticRegistry(); registry.available = false;
  assert.equal(registry.update(21, 'synthetic-head-21'), HOLD);
  assert.equal(await registry.claim('n-outage'), HOLD);
});
test('lost update response remains ambiguous and must not be assumed accepted by caller', () => {
  const registry = new SyntheticRegistry();
  assert.equal(registry.update(21, 'synthetic-head-21', true), 'UNKNOWN_HOLD');
  assert.deepEqual(registry.head, { revision: 21, digest: 'synthetic-head-21' });
});
test('automatic trust reset prohibited even with review evidence', () => {
  const registry = new SyntheticRegistry();
  assert.equal(registry.recover({ independentHeadVerified:true, twoReviewers:true, continuityVerified:true, autoReset:true }), HOLD);
  assert.equal(registry.recover({ independentHeadVerified:true, twoReviewers:true, continuityVerified:true, autoReset:false }), 'READ_ONLY_REVIEW_ELIGIBLE');
});
test('missing independent evidence prevents recovery', () => {
  const registry = new SyntheticRegistry();
  for (const key of ['independentHeadVerified','twoReviewers','continuityVerified']) {
    const input = { independentHeadVerified:true, twoReviewers:true, continuityVerified:true, autoReset:false };
    input[key] = false;
    assert.equal(registry.recover(input), HOLD);
  }
});

import test from 'node:test';
import assert from 'node:assert/strict';

// Synthetic offline model only. No secrets, real ledger, private code, or trading.
const HOLD = 'HOLD';
class SyntheticAuthority {
  constructor() { this.head = { revision: 10, digest: 'synthetic-head-10' }; this.used = new Set(); this.available = true; }
  verify({ revision, digest, nonce, scope = 'demo:paper', continuity = true }) {
    if (!this.available || !continuity || scope !== 'demo:paper') return HOLD;
    if (revision !== this.head.revision || digest !== this.head.digest) return HOLD;
    if (typeof nonce !== 'string' || !nonce || this.used.has(nonce)) return HOLD;
    this.used.add(nonce);
    return 'READ_ONLY_VERIFIED';
  }
  advance(revision, digest) {
    if (!this.available || !Number.isSafeInteger(revision) || revision !== this.head.revision + 1 || !digest) return HOLD;
    this.head = { revision, digest };
    return 'SYNTHETIC_HEAD_ADVANCED';
  }
}
test('rejects rollback to old ledger revision and digest', () => {
  const a = new SyntheticAuthority();
  assert.equal(a.advance(11, 'synthetic-head-11'), 'SYNTHETIC_HEAD_ADVANCED');
  assert.equal(a.verify({revision:10,digest:'synthetic-head-10',nonce:'n-old'}), HOLD);
});
test('rejects forged future revision', () => {
  const a = new SyntheticAuthority();
  assert.equal(a.verify({revision:12,digest:'forged',nonce:'n-future'}), HOLD);
});
test('rejects replay of consumed challenge', () => {
  const a = new SyntheticAuthority();
  const request = {revision:10,digest:'synthetic-head-10',nonce:'n-1'};
  assert.equal(a.verify(request), 'READ_ONLY_VERIFIED');
  assert.equal(a.verify(request), HOLD);
});
test('rejects missing continuity and incorrect scope', () => {
  const a = new SyntheticAuthority();
  assert.equal(a.verify({revision:10,digest:'synthetic-head-10',nonce:'n-2',continuity:false}), HOLD);
  assert.equal(a.verify({revision:10,digest:'synthetic-head-10',nonce:'n-3',scope:'other:live'}), HOLD);
});
test('authority outage blocks both verification and head advancement', () => {
  const a = new SyntheticAuthority(); a.available = false;
  assert.equal(a.verify({revision:10,digest:'synthetic-head-10',nonce:'n-4'}), HOLD);
  assert.equal(a.advance(11,'synthetic-head-11'), HOLD);
});
test('head advances only one revision at a time', () => {
  const a = new SyntheticAuthority();
  assert.equal(a.advance(9,'old'), HOLD);
  assert.equal(a.advance(12,'skip'), HOLD);
  assert.deepEqual(a.head,{revision:10,digest:'synthetic-head-10'});
});

import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash, generateKeyPairSync, sign, verify } from 'node:crypto';

// Isolated synthetic portfolio journal; no broker, orders, or live market data.
const hash = x => createHash('sha256').update(JSON.stringify(x)).digest('hex');
const initial = Object.freeze({ cashCents: 100000, shares: 0, trading: false });
function setup() {
  const keys = generateKeyPairSync('ed25519');
  return { entries: [], anchor: null, floor: 0, ...keys };
}
function snapshot(f) {
  let state = { ...initial }, prev = 'GENESIS';
  const ids = new Set();
  for (let i = 0; i < f.entries.length; i++) {
    const e = f.entries[i];
    if (e.seq !== i + 1 || e.prev !== prev || ids.has(e.id)) throw Error('sequence or replay');
    if (!Number.isSafeInteger(e.amountCents) || e.amountCents <= 0 || typeof e.id !== 'string' || !e.id) throw Error('invalid event');
    ids.add(e.id);
    if (e.kind === 'deposit') state.cashCents += e.amountCents;
    else if (e.kind === 'withdraw') state.cashCents -= e.amountCents;
    else throw Error('unsupported event');
    if (!Number.isSafeInteger(state.cashCents) || state.cashCents < 0) throw Error('invalid balance');
    prev = hash(e);
  }
  if (state.trading !== false) throw Error('trading enabled');
  return { state, tip: prev, count: f.entries.length };
}
function seal(f) {
  const s = snapshot(f);
  const payload = { count: s.count, tip: s.tip, state: s.state };
  f.anchor = { payload, signature: sign(null, Buffer.from(JSON.stringify(payload)), f.privateKey).toString('base64') };
  f.floor = s.count; // Simulated independent monotonic anchor.
}
function validate(f) {
  if (!f.anchor || !f.anchor.payload || !f.anchor.signature) throw Error('missing anchor');
  const s = snapshot(f), p = f.anchor.payload;
  if (s.count < f.floor) throw Error('rollback');
  if (s.count !== p.count || s.tip !== p.tip || hash(s.state) !== hash(p.state)) throw Error('tampered journal');
  if (!verify(null, Buffer.from(JSON.stringify(p)), f.publicKey, Buffer.from(f.anchor.signature, 'base64'))) throw Error('invalid signature');
  return s.state;
}
function append(f, kind, amountCents, id) {
  validate(f);
  const before = snapshot(f);
  const event = { seq: before.count + 1, prev: before.tip, id, kind, amountCents };
  f.entries.push(event);
  try { seal(f); } catch (err) { f.entries.pop(); throw err; }
}

test('genesis is verifiable and trading stays disabled', () => {
  const f = setup(); seal(f); assert.deepEqual(validate(f), initial);
});
test('authorized deposits and withdrawals preserve exact cents', () => {
  const f = setup(); seal(f); append(f, 'deposit', 2500, 'a'); append(f, 'withdraw', 1200, 'b');
  assert.equal(validate(f).cashCents, 101300);
});
test('editing a journal event is detected', () => {
  const f = setup(); seal(f); append(f, 'deposit', 100, 'a'); f.entries[0].amountCents = 999;
  assert.throws(() => validate(f), /tampered/);
});
test('deleting the latest entry is rejected by trusted floor', () => {
  const f = setup(); seal(f); append(f, 'deposit', 100, 'a'); f.entries.pop();
  assert.throws(() => validate(f), /rollback/);
});
test('reordering events is rejected', () => {
  const f = setup(); seal(f); append(f, 'deposit', 100, 'a'); append(f, 'deposit', 200, 'b');
  f.entries.reverse(); assert.throws(() => validate(f), /sequence/);
});
test('duplicate event ID is rejected', () => {
  const f = setup(); seal(f); append(f, 'deposit', 100, 'a');
  assert.throws(() => append(f, 'deposit', 100, 'a'), /replay/);
});
test('negative, fractional and zero amounts are rejected', () => {
  for (const value of [-1, 0, 1.5]) {
    const f = setup(); seal(f); assert.throws(() => append(f, 'deposit', value, 'a'), /invalid event/);
  }
});
test('overdraft fails closed', () => {
  const f = setup(); seal(f); assert.throws(() => append(f, 'withdraw', 100001, 'a'), /invalid balance/);
});
test('editing journal and anchor without signing key is rejected', () => {
  const f = setup(); seal(f); append(f, 'deposit', 100, 'a');
  f.entries[0].amountCents = 500; const s = snapshot(f);
  f.anchor.payload = { count: s.count, tip: s.tip, state: s.state };
  assert.throws(() => validate(f), /invalid signature/);
});
test('missing anchor fails closed', () => {
  const f = setup(); seal(f); f.anchor = null; assert.throws(() => validate(f), /missing anchor/);
});
test('unsupported trade event cannot activate trading', () => {
  const f = setup(); seal(f); assert.throws(() => append(f, 'buy', 100, 'a'), /unsupported event/);
  assert.equal(f.entries.length, 0); assert.equal(validate(f).trading, false);
});

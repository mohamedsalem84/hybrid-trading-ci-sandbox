import test from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, readFileSync, writeFileSync, renameSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { randomUUID, createHash } from 'node:crypto';

// Synthetic fixture only. The witness is a separate local test file, NOT an independent service.
function hash(value) { return createHash('sha256').update(JSON.stringify(value)).digest('hex'); }
function setup(t) {
  const dir = mkdtempSync(join(tmpdir(), 'phase6-'));
  t.after(() => rmSync(dir, { recursive: true, force: true }));
  const ledger = join(dir, 'ledger.json');
  const witness = join(dir, 'witness.json');
  const initial = { version: 1, consumed: [], revoked: [], key: 'test-key-a', trust: 'active', trading: false };
  writeFileSync(ledger, JSON.stringify(initial));
  writeFileSync(witness, JSON.stringify({ version: 1, digest: hash(initial) }));
  return { ledger, witness };
}
function load(p) { return JSON.parse(readFileSync(p, 'utf8')); }
function save(p, value) { const temp = p + '.tmp'; writeFileSync(temp, JSON.stringify(value)); renameSync(temp, p); }
function verify(p) {
  const state = load(p.ledger), anchor = load(p.witness);
  if (state.version !== anchor.version || hash(state) !== anchor.digest) throw Error('untrusted state');
  return state;
}
function advance(p, mutate) {
  const next = structuredClone(verify(p));
  mutate(next);
  next.version++;
  save(p.ledger, next);
  save(p.witness, { version: next.version, digest: hash(next) });
}
function consume(p, nonce) {
  const state = verify(p);
  if (state.consumed.includes(nonce) || state.trust !== 'active') throw Error('replay or untrusted');
  advance(p, next => next.consumed.push(nonce));
}

test('consumed nonce stays rejected after reloading state', t => {
  const p = setup(t), nonce = randomUUID();
  consume(p, nonce);
  assert.throws(() => consume(p, nonce), /replay/);
  assert.ok(verify(p).consumed.includes(nonce));
});
test('rollback of ledger is rejected against unchanged witness', t => {
  const p = setup(t), old = readFileSync(p.ledger);
  consume(p, randomUUID());
  writeFileSync(p.ledger, old);
  assert.throws(() => verify(p), /untrusted/);
});
test('revoked key remains revoked after reload and rotation', t => {
  const p = setup(t);
  advance(p, s => { s.revoked.push(s.key); s.key = 'test-key-b'; });
  assert.ok(verify(p).revoked.includes('test-key-a'));
  assert.equal(verify(p).key, 'test-key-b');
  assert.notEqual(verify(p).key, 'test-key-a');
});
test('missing witness prevents recovery', t => {
  const p = setup(t);
  rmSync(p.witness);
  assert.throws(() => verify(p));
});
test('tampered witness or ledger prevents trust', t => {
  const p = setup(t);
  const changed = load(p.ledger); changed.trust = 'active'; changed.trading = true;
  save(p.ledger, changed);
  assert.throws(() => verify(p), /untrusted/);
});
test('recovery never enables trading', t => {
  const p = setup(t);
  advance(p, s => { s.trust = 'suspended'; });
  advance(p, s => { s.trust = 'active'; });
  assert.equal(verify(p).trading, false);
});
test('corrupted persisted JSON fails closed', t => {
  const p = setup(t);
  writeFileSync(p.ledger, '{');
  assert.throws(() => verify(p));
});

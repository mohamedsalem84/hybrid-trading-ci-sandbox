import test from 'node:test';
import assert from 'node:assert/strict';
import { generateKeyPairSync, sign, verify, createHash } from 'node:crypto';

// Synthetic only: trusted verifier state and signing key are kept outside attacker-controlled storage.
const digest = x => createHash('sha256').update(JSON.stringify(x)).digest('hex');
function fixture() {
  const { privateKey, publicKey } = generateKeyPairSync('ed25519');
  const ledger = { version: 1, trading: false, trust: 'active', consumed: [] };
  const checkpoint = { version: ledger.version, digest: digest(ledger) };
  const signature = sign(null, Buffer.from(JSON.stringify(checkpoint)), privateKey).toString('base64');
  return { ledger, checkpoint, signature, privateKey, publicKey, minimumVersion: 1 };
}
function validate(f) {
  if (!f.ledger || !f.checkpoint || typeof f.signature !== 'string') throw Error('missing evidence');
  if (!Number.isSafeInteger(f.ledger.version) || f.ledger.version < f.minimumVersion) throw Error('rollback');
  if (f.checkpoint.version !== f.ledger.version || f.checkpoint.digest !== digest(f.ledger)) throw Error('untrusted ledger');
  if (!verify(null, Buffer.from(JSON.stringify(f.checkpoint)), f.publicKey, Buffer.from(f.signature, 'base64'))) throw Error('invalid signature');
  if (f.ledger.trading !== false) throw Error('trading disabled');
  return true;
}
function advance(f, mutation) {
  validate(f);
  const next = structuredClone(f.ledger);
  mutation(next);
  next.version++;
  next.trading = false;
  const checkpoint = { version: next.version, digest: digest(next) };
  const signature = sign(null, Buffer.from(JSON.stringify(checkpoint)), f.privateKey).toString('base64');
  f.ledger = next;
  f.checkpoint = checkpoint;
  f.signature = signature;
  f.minimumVersion = next.version; // Trusted monotonic floor; not stored alongside ledger.
}

test('valid signed checkpoint verifies without enabling trading', () => {
  const f = fixture(); assert.equal(validate(f), true); assert.equal(f.ledger.trading, false);
});
test('ledger tampering is rejected', () => {
  const f = fixture(); f.ledger.trust = 'active-again'; assert.throws(() => validate(f), /untrusted/);
});
test('editing ledger and checkpoint together cannot forge signature', () => {
  const f = fixture(); f.ledger.consumed.push('nonce'); f.checkpoint.digest = digest(f.ledger);
  assert.throws(() => validate(f), /invalid signature/);
});
test('replaying an older valid signed snapshot is rejected by trusted version floor', () => {
  const f = fixture(); const old = { ledger: structuredClone(f.ledger), checkpoint: structuredClone(f.checkpoint), signature: f.signature };
  advance(f, s => s.consumed.push('nonce'));
  Object.assign(f, old);
  assert.throws(() => validate(f), /rollback/);
});
test('missing signature fails closed', () => {
  const f = fixture(); f.signature = undefined; assert.throws(() => validate(f), /missing evidence/);
});
test('signature from unrelated key is rejected', () => {
  const f = fixture(); const other = fixture(); f.signature = other.signature;
  // Sign a different payload so the unrelated signature cannot accidentally match.
  other.checkpoint.digest = 'different';
  f.signature = sign(null, Buffer.from(JSON.stringify(other.checkpoint)), other.privateKey).toString('base64');
  assert.throws(() => validate(f), /invalid signature/);
});
test('trading flag cannot be enabled even with a valid signature', () => {
  const f = fixture(); f.ledger.trading = true;
  f.checkpoint.digest = digest(f.ledger);
  f.signature = sign(null, Buffer.from(JSON.stringify(f.checkpoint)), f.privateKey).toString('base64');
  assert.throws(() => validate(f), /trading disabled/);
});
test('corrupted signature fails closed', () => {
  const f = fixture(); f.signature = Buffer.alloc(64).toString('base64');
  assert.throws(() => validate(f), /invalid signature/);
});

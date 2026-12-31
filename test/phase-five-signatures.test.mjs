import test from 'node:test';
import assert from 'node:assert/strict';
import { generateKeyPairSync, sign, verify } from 'node:crypto';

// Test-only ephemeral Ed25519 keys. No keys or signatures are committed to Git.
const HOLD = 'HOLD';
const { publicKey: firstPublic, privateKey: firstPrivate } = generateKeyPairSync('ed25519');
const { publicKey: nextPublic, privateKey: nextPrivate } = generateKeyPairSync('ed25519');
const { publicKey: attackerPublic, privateKey: attackerPrivate } = generateKeyPairSync('ed25519');
const keys = new Map([['test-key-1', { publicKey: firstPublic, active: true }], ['test-key-2', { publicKey: nextPublic, active: false }]]);
const used = new Set();
const canonical = ({ domain, portfolio, environment, revision, digest, challenge }) => JSON.stringify([domain,portfolio,environment,revision,digest,challenge]);
const base = { domain:'synthetic-readonly', portfolio:'demo-portfolio', environment:'sandbox', revision:5, digest:'synthetic-head-5', challenge:'challenge-1' };
const signed = (payload, keyId, privateKey) => ({ payload, keyId, signature: sign(null, Buffer.from(canonical(payload)), privateKey) });
function check(envelope, expectedChallenge) {
  if (!envelope || !envelope.payload || !Buffer.isBuffer(envelope.signature)) return HOLD;
  const key = keys.get(envelope.keyId);
  if (!key || !key.active) return HOLD;
  const p = envelope.payload;
  if (p.domain !== base.domain || p.portfolio !== base.portfolio || p.environment !== base.environment) return HOLD;
  if (p.revision !== base.revision || p.digest !== base.digest || p.challenge !== expectedChallenge) return HOLD;
  if (used.has(p.challenge)) return HOLD;
  if (!verify(null, Buffer.from(canonical(p)), key.publicKey, envelope.signature)) return HOLD;
  used.add(p.challenge);
  return 'READ_ONLY_VERIFIED';
}
test('genuine ephemeral Ed25519 signature verifies once', () => {
  assert.equal(check(signed(base,'test-key-1',firstPrivate),'challenge-1'), 'READ_ONLY_VERIFIED');
  assert.equal(check(signed(base,'test-key-1',firstPrivate),'challenge-1'), HOLD);
});
test('forged signature and unknown key are rejected', () => {
  assert.equal(check(signed({...base,challenge:'forged'},'test-key-1',attackerPrivate),'forged'), HOLD);
  assert.equal(check(signed({...base,challenge:'unknown'},'unknown-key',attackerPrivate),'unknown'), HOLD);
  assert.ok(attackerPublic);
});
test('tampering with signed portfolio or environment is rejected', () => {
  const original = signed({...base,challenge:'tamper'},'test-key-1',firstPrivate);
  assert.equal(check({...original,payload:{...original.payload,portfolio:'other'}},'tamper'), HOLD);
  assert.equal(check({...original,payload:{...original.payload,environment:'live'}},'tamper'), HOLD);
});
test('wrong challenge and stale replay are rejected', () => {
  assert.equal(check(signed({...base,challenge:'old'},'test-key-1',firstPrivate),'fresh'), HOLD);
  const request = signed({...base,challenge:'once'},'test-key-1',firstPrivate);
  assert.equal(check(request,'once'),'READ_ONLY_VERIFIED');
  assert.equal(check(request,'once'),HOLD);
});
test('rotated key accepted, revoked old key rejected', () => {
  keys.set('test-key-1',{publicKey:firstPublic,active:false});
  keys.set('test-key-2',{publicKey:nextPublic,active:true});
  assert.equal(check(signed({...base,challenge:'revoked'},'test-key-1',firstPrivate),'revoked'),HOLD);
  assert.equal(check(signed({...base,challenge:'rotated'},'test-key-2',nextPrivate),'rotated'),'READ_ONLY_VERIFIED');
});
test('missing signature is rejected', () => {
  assert.equal(check({payload:{...base,challenge:'missing'},keyId:'test-key-2'},'missing'),HOLD);
});

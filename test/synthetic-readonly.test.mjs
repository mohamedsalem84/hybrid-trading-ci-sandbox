import test from 'node:test';
import assert from 'node:assert/strict';

// Entirely synthetic, self-contained and intentionally non-production.
function verify({ rootPinned, sequence, expectedSequence, compromised }) {
  if (!rootPinned || compromised || sequence !== expectedSequence) return 'HOLD';
  return 'READ_ONLY_VERIFIED';
}

test('synthetic matching checkpoint is read-only', () => {
  assert.equal(verify({ rootPinned: true, sequence: 7, expectedSequence: 7, compromised: false }), 'READ_ONLY_VERIFIED');
});
test('synthetic stale checkpoint fails closed', () => {
  assert.equal(verify({ rootPinned: true, sequence: 6, expectedSequence: 7, compromised: false }), 'HOLD');
});
test('synthetic compromised authority fails closed', () => {
  assert.equal(verify({ rootPinned: true, sequence: 7, expectedSequence: 7, compromised: true }), 'HOLD');
});

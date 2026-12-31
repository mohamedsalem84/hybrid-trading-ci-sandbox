import test from 'node:test';
import assert from 'node:assert/strict';

// Entirely synthetic fixture. No private source code, credentials, real authority, or trading.
const HOLD = 'HOLD';
function review({ pinnedRoot, verifiedHead, independentReviewers, continuity, resetRequested, compromised }) {
  if (!pinnedRoot || !verifiedHead || !independentReviewers || !continuity) return HOLD;
  if (resetRequested || compromised) return HOLD;
  return 'READ_ONLY_REVIEW_ELIGIBLE';
}
const baseline = { pinnedRoot:true, verifiedHead:true, independentReviewers:true, continuity:true, resetRequested:false, compromised:false };
test('synthetic valid evidence only permits read-only review', () => {
  assert.equal(review(baseline), 'READ_ONLY_REVIEW_ELIGIBLE');
});
test('synthetic compromised authority fails closed', () => {
  assert.equal(review({...baseline,compromised:true}), HOLD);
});
test('synthetic reset is denied', () => {
  assert.equal(review({...baseline,resetRequested:true}), HOLD);
});
test('synthetic missing independent evidence fails closed', () => {
  for (const key of ['pinnedRoot','verifiedHead','independentReviewers','continuity']) assert.equal(review({...baseline,[key]:false}), HOLD);
});

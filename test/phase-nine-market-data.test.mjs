import test from 'node:test';
import assert from 'node:assert/strict';
// Synthetic fixtures only; provider independence must be established outside this suite.
const NOW = Date.parse('2026-12-31T09:00:00Z'), DAY = 86400000;
const base = { symbol: 'TEST.EGX', time: '2026-12-30T00:00:00Z', open: 100, high: 105, low: 98, close: 102, volume: 1000 };
const sources = { a: { provider: 'provider-a', upstream: 'feed-1', independent: true }, b: { provider: 'provider-b', upstream: 'feed-2', independent: true } };
const bar = (changes = {}) => ({ ...base, ...changes });
function validateBar(x) {
  if (!x || typeof x.symbol !== 'string' || !/^[A-Z0-9.]+$/.test(x.symbol)) throw Error('invalid symbol');
  if (typeof x.time !== 'string' || !/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{3})?Z$/.test(x.time)) throw Error('invalid timestamp');
  const time = Date.parse(x.time);
  if (!Number.isFinite(time) || new Date(time).toISOString().replace('.000Z', 'Z') !== x.time.replace('.000Z', 'Z')) throw Error('invalid timestamp');
  for (const k of ['open', 'high', 'low', 'close']) if (!Number.isFinite(x[k]) || x[k] <= 0) throw Error('invalid price');
  if (!Number.isSafeInteger(x.volume) || x.volume < 0) throw Error('invalid volume');
  if (x.high < Math.max(x.open, x.close, x.low) || x.low > Math.min(x.open, x.close, x.high)) throw Error('OHLC inconsistency');
  return time;
}
function gate(a, b, config = sources, now = NOW) {
  const ta = validateBar(a), tb = validateBar(b);
  if (!config?.a?.independent || !config?.b?.independent || config.a.provider === config.b.provider || config.a.upstream === config.b.upstream) throw Error('independence not established');
  if (a.symbol !== b.symbol || ta !== tb) throw Error('misaligned bars');
  if (ta > now || now - ta > 3 * DAY) throw Error('stale or future bar');
  for (const k of ['open', 'high', 'low', 'close']) if (Math.abs(a[k] - b[k]) / Math.max(a[k], b[k]) > 0.005) throw Error('price disagreement');
  if (a.volume !== b.volume) throw Error('volume disagreement');
  return { accepted: true, tradingEnabled: false };
}
function validateSeries(bars) {
  let last = -Infinity;
  for (const b of bars) { const t = validateBar(b); if (t <= last) throw Error('duplicate or unordered timestamp'); last = t; }
  return true;
}
test('two configured independent matching sources pass but do not enable trading', () => { assert.deepEqual(gate(bar(), bar()), { accepted: true, tradingEnabled: false }); });
test('missing second source fails closed', () => { assert.throws(() => gate(bar(), null), /invalid symbol/); });
test('same upstream is not independent', () => { assert.throws(() => gate(bar(), bar(), { a: sources.a, b: { ...sources.b, upstream: 'feed-1' } }), /independence/); });
test('unverified independence is rejected', () => { assert.throws(() => gate(bar(), bar(), { a: sources.a, b: { ...sources.b, independent: false } }), /independence/); });
test('high below close is rejected', () => { assert.throws(() => gate(bar({ high: 101 }), bar()), /OHLC/); });
test('low above open is rejected', () => { assert.throws(() => gate(bar({ low: 101 }), bar()), /OHLC/); });
test('negative volume is rejected', () => { assert.throws(() => gate(bar({ volume: -1 }), bar()), /volume/); });
test('nonfinite price is rejected', () => { assert.throws(() => gate(bar({ close: NaN }), bar()), /price/); });
test('material source price disagreement is rejected', () => { assert.throws(() => gate(bar(), bar({ close: 104 })), /disagreement/); });
test('volume mismatch is rejected', () => { assert.throws(() => gate(bar(), bar({ volume: 900 })), /volume disagreement/); });
test('symbol mismatch is rejected', () => { assert.throws(() => gate(bar(), bar({ symbol: 'OTHER.EGX' })), /misaligned/); });
test('timestamp mismatch is rejected', () => { assert.throws(() => gate(bar(), bar({ time: '2026-12-29T00:00:00Z' })), /misaligned/); });
test('stale or future bars are rejected', () => {
  assert.throws(() => gate(bar({ time: '2026-12-20T00:00:00Z' }), bar({ time: '2026-12-20T00:00:00Z' })), /stale/);
  assert.throws(() => gate(bar({ time: '2027-01-01T00:00:00Z' }), bar({ time: '2027-01-01T00:00:00Z' })), /future/);
});
test('duplicate or unsorted history is rejected', () => {
  assert.throws(() => validateSeries([bar(), bar()]), /duplicate/);
  assert.throws(() => validateSeries([bar(), bar({ time: '2026-12-29T00:00:00Z' })]), /unordered/);
});
test('invalid timestamp is rejected', () => { assert.throws(() => gate(bar({ time: 'not-a-date' }), bar()), /timestamp/); });

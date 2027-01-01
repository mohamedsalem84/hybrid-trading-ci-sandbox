// Public standalone synthetic contract. No private project code, real quotes or secrets.
import test from 'node:test';
import assert from 'node:assert/strict';

async function recordCycle(asset, collect, persist) {
  let row;
  try {
    const quote = await collect(asset);
    if (!Number.isFinite(quote) || quote <= 0) throw new Error('INVALID_QUOTE');
    row = { asset, status: 'MATCH_FOR_MONITORING_ONLY', difference_pct: 0, trusted_for_trading: false };
  } catch {
    row = { asset, status: 'REJECTED', difference_pct: null, trusted_for_trading: false };
  }
  try {
    await persist(row);
    return { row, audit: 'RECORDED' };
  } catch {
    return { row, audit: 'WRITE_FAILED' };
  }
}

test('missing BTC response records rejection without synthetic price', async () => {
  const rows = [];
  const result = await recordCycle('BTC', async () => { throw new Error('source unavailable'); }, async row => rows.push(row));
  assert.equal(result.audit, 'RECORDED');
  assert.deepEqual(rows.map(r => r.status), ['REJECTED']);
  assert.equal(rows[0].difference_pct, null);
  assert.equal(rows[0].trusted_for_trading, false);
});

test('ETH remains independent when BTC fails', async () => {
  const rows = [];
  await recordCycle('BTC', async () => { throw Error('timeout'); }, async row => rows.push(row));
  await recordCycle('ETH', async () => 100, async row => rows.push(row));
  assert.deepEqual(rows.map(r => [r.asset, r.status]), [['BTC','REJECTED'], ['ETH','MATCH_FOR_MONITORING_ONLY']]);
});

test('database write failure remains visible, not falsely recorded', async () => {
  const result = await recordCycle('BTC', async () => { throw Error('invalid'); }, async () => { throw Error('D1 down'); });
  assert.equal(result.audit, 'WRITE_FAILED');
  assert.equal(result.row.trusted_for_trading, false);
});

test('nonpositive or nonfinite synthetic quote is rejected', async () => {
  for (const value of [0, -1, NaN, Infinity]) {
    const rows = [];
    await recordCycle('BTC', async () => value, async row => rows.push(row));
    assert.equal(rows[0].status, 'REJECTED');
  }
});

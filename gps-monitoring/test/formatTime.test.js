const test = require('node:test');
const assert = require('node:assert');
const { formatTashkentTime } = require('../src/formatTime');

test('formatTashkentTime renders an ISO UTC timestamp in Asia/Tashkent (UTC+5)', () => {
  // 2026-06-15T04:43:27.000Z == 09:43:27 in Tashkent (UTC+5, no DST).
  const out = formatTashkentTime('2026-06-15T04:43:27.000Z');
  assert.match(out, /09:43:27/);
  assert.match(out, /2026/);
});

test('formatTashkentTime returns null for a null/undefined input', () => {
  assert.strictEqual(formatTashkentTime(null), null);
  assert.strictEqual(formatTashkentTime(undefined), null);
});

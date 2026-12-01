const test = require('node:test');
const assert = require('node:assert');
const { createDb } = require('../src/db');
const { getSetting } = require('../src/settings');
const {
  reportWindow,
  buildEmployeeReport,
  runScheduledReports,
} = require('../src/reportRunner');

function seedConsentedEmployee(db, name = 'Jasur') {
  const now = new Date().toISOString();
  const { lastInsertRowid: employeeId } = db.prepare(
    'INSERT INTO employees (name, phone, position, created_at) VALUES (?, ?, ?, ?)'
  ).run(name, '+998900000000', 'courier', now);
  db.prepare('INSERT INTO consents (employee_id, token, status, consented_at) VALUES (?, ?, ?, ?)')
    .run(employeeId, `tok-${employeeId}`, 'consented', now);
  return employeeId;
}

function addNamedZone(db, name, lat, lng, radius) {
  const { lastInsertRowid } = db.prepare(
    'INSERT INTO named_zones (name, center_lat, center_lng, radius_m, created_at) VALUES (?, ?, ?, ?, ?)'
  ).run(name, lat, lng, radius, new Date().toISOString());
  return lastInsertRowid;
}

test('reportWindow: 09:00 local (Tashkent, UTC+5) to "now" on the same local calendar day', async () => {
  // 2026-06-15T10:00:00Z = 2026-06-15 15:00 Tashkent time.
  const now = new Date('2026-06-15T10:00:00Z');
  const { start, end } = reportWindow(now);
  assert.strictEqual(start, '2026-06-15T04:00:00.000Z'); // 09:00 Tashkent == 04:00 UTC
  assert.strictEqual(end, now.toISOString());
});

test('buildEmployeeReport: sums a closed zone visit that falls fully inside the window', async () => {
  const db = createDb(':memory:');
  const employeeId = seedConsentedEmployee(db);
  const zoneId = addNamedZone(db, 'Markaz', 41.3, 69.2, 500);
  db.prepare('INSERT INTO zone_visits (employee_id, named_zone_id, entered_at, left_at) VALUES (?, ?, ?, ?)')
    .run(employeeId, zoneId, '2026-06-15T05:00:00.000Z', '2026-06-15T05:30:00.000Z');
  db.prepare('INSERT INTO locations (employee_id, lat, lng, recorded_at) VALUES (?, ?, ?, ?)')
    .run(employeeId, 41.3, 69.2, '2026-06-15T05:30:00.000Z');

  const report = buildEmployeeReport(db, employeeId, '2026-06-15T04:00:00.000Z', '2026-06-15T10:00:00.000Z');

  assert.strictEqual(report.employeeName, 'Jasur');
  assert.strictEqual(report.hasActivity, true);
  assert.deepStrictEqual(report.zones, [{ name: 'Markaz', minutes: 30 }]);
});

test('buildEmployeeReport: an open visit (still inside) counts up to the window end', async () => {
  const db = createDb(':memory:');
  const employeeId = seedConsentedEmployee(db);
  const zoneId = addNamedZone(db, 'Markaz', 41.3, 69.2, 500);
  db.prepare('INSERT INTO zone_visits (employee_id, named_zone_id, entered_at, left_at) VALUES (?, ?, ?, NULL)')
    .run(employeeId, zoneId, '2026-06-15T09:45:00.000Z');
  db.prepare('INSERT INTO locations (employee_id, lat, lng, recorded_at) VALUES (?, ?, ?, ?)')
    .run(employeeId, 41.3, 69.2, '2026-06-15T09:45:00.000Z');

  const report = buildEmployeeReport(db, employeeId, '2026-06-15T04:00:00.000Z', '2026-06-15T10:00:00.000Z');

  assert.deepStrictEqual(report.zones, [{ name: 'Markaz', minutes: 15 }]);
});

test('buildEmployeeReport: a visit entirely before the window does not count', async () => {
  const db = createDb(':memory:');
  const employeeId = seedConsentedEmployee(db);
  const zoneId = addNamedZone(db, 'Markaz', 41.3, 69.2, 500);
  db.prepare('INSERT INTO zone_visits (employee_id, named_zone_id, entered_at, left_at) VALUES (?, ?, ?, ?)')
    .run(employeeId, zoneId, '2026-06-15T01:00:00.000Z', '2026-06-15T02:00:00.000Z');

  const report = buildEmployeeReport(db, employeeId, '2026-06-15T04:00:00.000Z', '2026-06-15T10:00:00.000Z');

  assert.deepStrictEqual(report.zones, []);
  assert.strictEqual(report.hasActivity, false);
});

test('buildEmployeeReport: two separate visits to the same zone are summed together', async () => {
  const db = createDb(':memory:');
  const employeeId = seedConsentedEmployee(db);
  const zoneId = addNamedZone(db, 'Markaz', 41.3, 69.2, 500);
  db.prepare('INSERT INTO zone_visits (employee_id, named_zone_id, entered_at, left_at) VALUES (?, ?, ?, ?)')
    .run(employeeId, zoneId, '2026-06-15T05:00:00.000Z', '2026-06-15T05:10:00.000Z');
  db.prepare('INSERT INTO zone_visits (employee_id, named_zone_id, entered_at, left_at) VALUES (?, ?, ?, ?)')
    .run(employeeId, zoneId, '2026-06-15T06:00:00.000Z', '2026-06-15T06:20:00.000Z');

  const report = buildEmployeeReport(db, employeeId, '2026-06-15T04:00:00.000Z', '2026-06-15T10:00:00.000Z');

  assert.deepStrictEqual(report.zones, [{ name: 'Markaz', minutes: 30 }]);
});

test('runScheduledReports: notifies Telegram once at 14:00 local and marks the date as sent', async () => {
  const db = createDb(':memory:');
  seedConsentedEmployee(db);
  const fourteenLocalAsUtc = new Date('2026-06-15T09:00:00.000Z'); // 14:00 Tashkent

  const lines = [];
  const originalLog = console.log;
  console.log = (line) => lines.push(line);
  try {
    await runScheduledReports(db, fourteenLocalAsUtc);
  } finally {
    console.log = originalLog;
  }

  assert.ok(lines.some((l) => l.includes('[Telegram]') && l.includes('14:00')));
  assert.strictEqual(getSetting(db, 'last_report_14_date', null), '2026-06-15');
});

test('runScheduledReports: does not re-send the same slot twice on the same local day', async () => {
  const db = createDb(':memory:');
  seedConsentedEmployee(db);
  const fourteenLocalAsUtc = new Date('2026-06-15T09:00:00.000Z');
  const fourteenOhTwo = new Date('2026-06-15T09:02:00.000Z');

  await runScheduledReports(db, fourteenLocalAsUtc);
  const lines = [];
  const originalLog = console.log;
  console.log = (line) => lines.push(line);
  try {
    await runScheduledReports(db, fourteenOhTwo);
  } finally {
    console.log = originalLog;
  }

  assert.strictEqual(lines.length, 0);
});

test('runScheduledReports: does nothing outside the 14:00/23:00 windows', async () => {
  const db = createDb(':memory:');
  seedConsentedEmployee(db);
  const noon = new Date('2026-06-15T07:00:00.000Z'); // 12:00 Tashkent

  const lines = [];
  const originalLog = console.log;
  console.log = (line) => lines.push(line);
  try {
    await runScheduledReports(db, noon);
  } finally {
    console.log = originalLog;
  }

  assert.strictEqual(lines.length, 0);
});

test('runScheduledReports: sends the 23:00 slot independently of the 14:00 slot on the same day', async () => {
  const db = createDb(':memory:');
  seedConsentedEmployee(db);
  await runScheduledReports(db, new Date('2026-06-15T09:00:00.000Z')); // 14:00
  const twentyThree = new Date('2026-06-15T18:00:00.000Z'); // 23:00 Tashkent

  const lines = [];
  const originalLog = console.log;
  console.log = (line) => lines.push(line);
  try {
    await runScheduledReports(db, twentyThree);
  } finally {
    console.log = originalLog;
  }

  assert.ok(lines.some((l) => l.includes('[Telegram]') && l.includes('23:00')));
});

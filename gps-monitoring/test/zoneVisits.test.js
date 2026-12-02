const test = require('node:test');
const assert = require('node:assert');
const { createDb } = require('../src/db');
const { trackZoneVisits } = require('../src/zoneVisits');

function seedEmployee(db) {
  const now = new Date().toISOString();
  const { lastInsertRowid: employeeId } = db.prepare(
    'INSERT INTO employees (name, phone, position, created_at) VALUES (?, ?, ?, ?)'
  ).run('Test Employee', '+998900000000', 'courier', now);
  return employeeId;
}

function seedNamedZone(db, name, lat, lng, radius) {
  const { lastInsertRowid: id } = db.prepare(
    'INSERT INTO named_zones (name, center_lat, center_lng, radius_m, created_at) VALUES (?, ?, ?, ?, ?)'
  ).run(name, lat, lng, radius, new Date().toISOString());
  return id;
}

test('trackZoneVisits opens a visit when a point falls inside a named zone', () => {
  const db = createDb(':memory:');
  const employeeId = seedEmployee(db);
  const zoneId = seedNamedZone(db, 'Sklad-1', 41.3, 69.2, 500);

  trackZoneVisits(db, employeeId, { lat: 41.3, lng: 69.2, recorded_at: '2026-12-01T10:00:00Z' });

  const visit = db.prepare('SELECT * FROM zone_visits WHERE employee_id = ? AND named_zone_id = ?')
    .get(employeeId, zoneId);
  assert.ok(visit);
  assert.strictEqual(visit.entered_at, '2026-12-01T10:00:00Z');
  assert.strictEqual(visit.left_at, null);
});

test('trackZoneVisits does not open a second visit while still inside the same zone', () => {
  const db = createDb(':memory:');
  const employeeId = seedEmployee(db);
  seedNamedZone(db, 'Sklad-1', 41.3, 69.2, 500);

  trackZoneVisits(db, employeeId, { lat: 41.3, lng: 69.2, recorded_at: '2026-12-01T10:00:00Z' });
  trackZoneVisits(db, employeeId, { lat: 41.3001, lng: 69.2, recorded_at: '2026-12-01T10:05:00Z' });

  const count = db.prepare('SELECT COUNT(*) AS n FROM zone_visits WHERE employee_id = ?').get(employeeId);
  assert.strictEqual(count.n, 1);
});

test('trackZoneVisits closes a visit (sets left_at) once the point moves outside the zone', () => {
  const db = createDb(':memory:');
  const employeeId = seedEmployee(db);
  seedNamedZone(db, 'Sklad-1', 41.3, 69.2, 500);

  trackZoneVisits(db, employeeId, { lat: 41.3, lng: 69.2, recorded_at: '2026-12-01T10:00:00Z' });
  // ~5.5km away -> outside the 500m radius
  trackZoneVisits(db, employeeId, { lat: 41.35, lng: 69.2, recorded_at: '2026-12-01T10:10:00Z' });

  const visit = db.prepare('SELECT * FROM zone_visits WHERE employee_id = ?').get(employeeId);
  assert.strictEqual(visit.left_at, '2026-12-01T10:10:00Z');
});

test('trackZoneVisits re-opens a new visit after leaving and coming back', () => {
  const db = createDb(':memory:');
  const employeeId = seedEmployee(db);
  const zoneId = seedNamedZone(db, 'Sklad-1', 41.3, 69.2, 500);

  trackZoneVisits(db, employeeId, { lat: 41.3, lng: 69.2, recorded_at: '2026-12-01T10:00:00Z' });
  trackZoneVisits(db, employeeId, { lat: 41.35, lng: 69.2, recorded_at: '2026-12-01T10:10:00Z' });
  trackZoneVisits(db, employeeId, { lat: 41.3, lng: 69.2, recorded_at: '2026-12-01T10:20:00Z' });

  const visits = db.prepare('SELECT * FROM zone_visits WHERE employee_id = ? AND named_zone_id = ? ORDER BY entered_at ASC')
    .all(employeeId, zoneId);
  assert.strictEqual(visits.length, 2);
  assert.strictEqual(visits[0].left_at, '2026-12-01T10:10:00Z');
  assert.strictEqual(visits[1].entered_at, '2026-12-01T10:20:00Z');
  assert.strictEqual(visits[1].left_at, null);
});

test('trackZoneVisits can track two overlapping zones independently', () => {
  const db = createDb(':memory:');
  const employeeId = seedEmployee(db);
  seedNamedZone(db, 'Zone-A', 41.3, 69.2, 1000);
  seedNamedZone(db, 'Zone-B', 41.3005, 69.2005, 1000); // overlaps Zone-A

  trackZoneVisits(db, employeeId, { lat: 41.3, lng: 69.2, recorded_at: '2026-12-01T10:00:00Z' });

  const count = db.prepare('SELECT COUNT(*) AS n FROM zone_visits WHERE employee_id = ? AND left_at IS NULL').get(employeeId);
  assert.strictEqual(count.n, 2); // inside both overlapping zones at once
});

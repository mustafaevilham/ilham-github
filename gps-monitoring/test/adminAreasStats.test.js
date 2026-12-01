const test = require('node:test');
const assert = require('node:assert');
const request = require('supertest');
const { createDb } = require('../src/db');
const { hashPassword } = require('../src/auth');
const { createApp } = require('../src/app');

async function buildLoggedInApp() {
  const db = createDb(':memory:');
  const app = createApp(db, {
    adminUsername: 'admin',
    adminPasswordHash: hashPassword('test-pass'),
    sessionSecret: 'test-secret',
  });
  const agent = request.agent(app);
  await agent.post('/admin/login').send({ username: 'admin', password: 'test-pass' });
  return { agent, db };
}

test('GET /admin/areas lists named zones and shows the add form', async () => {
  const { agent, db } = await buildLoggedInApp();
  db.prepare(
    'INSERT INTO named_zones (name, center_lat, center_lng, radius_m, created_at) VALUES (?, ?, ?, ?, ?)'
  ).run('Sklad-1', 41.3, 69.2, 500, new Date().toISOString());

  const res = await agent.get('/admin/areas');
  assert.strictEqual(res.status, 200);
  assert.match(res.text, /Sklad-1/);
});

test('POST /admin/areas creates a new named zone', async () => {
  const { agent, db } = await buildLoggedInApp();
  const res = await agent.post('/admin/areas').send({
    name: 'Mijoz-A', center_lat: '41.31', center_lng: '69.25', radius_m: '300',
  });
  assert.strictEqual(res.status, 302);

  const row = db.prepare('SELECT * FROM named_zones WHERE name = ?').get('Mijoz-A');
  assert.ok(row);
  assert.strictEqual(row.radius_m, 300);
});

test('POST /admin/areas/:id/delete removes the named zone', async () => {
  const { agent, db } = await buildLoggedInApp();
  const { lastInsertRowid: id } = db.prepare(
    'INSERT INTO named_zones (name, center_lat, center_lng, radius_m, created_at) VALUES (?, ?, ?, ?, ?)'
  ).run('ToDelete', 41.3, 69.2, 500, new Date().toISOString());

  const res = await agent.post(`/admin/areas/${id}/delete`);
  assert.strictEqual(res.status, 302);

  const row = db.prepare('SELECT * FROM named_zones WHERE id = ?').get(id);
  assert.strictEqual(row, undefined);
});

test('GET /admin/stats shows each employee\'s zone visits with duration', async () => {
  const { agent, db } = await buildLoggedInApp();
  const now = new Date().toISOString();
  const { lastInsertRowid: employeeId } = db.prepare(
    'INSERT INTO employees (name, phone, position, created_at) VALUES (?, ?, ?, ?)'
  ).run('Jasur', '+998901112233', 'courier', now);
  const { lastInsertRowid: zoneId } = db.prepare(
    'INSERT INTO named_zones (name, center_lat, center_lng, radius_m, created_at) VALUES (?, ?, ?, ?, ?)'
  ).run('Sklad-1', 41.3, 69.2, 500, now);
  db.prepare(
    'INSERT INTO zone_visits (employee_id, named_zone_id, entered_at, left_at) VALUES (?, ?, ?, ?)'
  ).run(employeeId, zoneId, '2026-12-01T10:00:00.000Z', '2026-12-01T10:30:00.000Z');

  const res = await agent.get('/admin/stats');
  assert.strictEqual(res.status, 200);
  assert.match(res.text, /Jasur/);
  assert.match(res.text, /Sklad-1/);
});

test('GET /admin/stats shows an ongoing visit (no left_at) as still inside', async () => {
  const { agent, db } = await buildLoggedInApp();
  const now = new Date().toISOString();
  const { lastInsertRowid: employeeId } = db.prepare(
    'INSERT INTO employees (name, phone, position, created_at) VALUES (?, ?, ?, ?)'
  ).run('Olim', '+998900000003', 'courier', now);
  const { lastInsertRowid: zoneId } = db.prepare(
    'INSERT INTO named_zones (name, center_lat, center_lng, radius_m, created_at) VALUES (?, ?, ?, ?, ?)'
  ).run('Zone-X', 41.3, 69.2, 500, now);
  db.prepare(
    'INSERT INTO zone_visits (employee_id, named_zone_id, entered_at, left_at) VALUES (?, ?, ?, NULL)'
  ).run(employeeId, zoneId, now);

  const res = await agent.get('/admin/stats');
  assert.strictEqual(res.status, 200);
  assert.match(res.text, /hali ichida/i);
});

const crypto = require('crypto');
const express = require('express');
const { verifyPassword, hashPassword, requireAdminAuth } = require('../auth');
const { sendSms } = require('../sms');
const {
  getSetting, setSetting, getConsentTemplate, renderConsentMessage, isAdminConfigured,
  getTrackingTitle, getConsentPageText,
} = require('../settings');

function adminRoutes(db, options) {
  const router = express.Router();

  // --- First-run setup (only when no admin password is configured yet) ---
  router.get('/setup', (req, res) => {
    if (isAdminConfigured(db)) return res.redirect('/admin/login');
    res.render('admin-setup', { error: null });
  });

  router.post('/setup', (req, res) => {
    if (isAdminConfigured(db)) return res.redirect('/admin/login'); // no takeover
    const { username, password, confirm } = req.body;
    if (!password || password.length < 4) {
      return res.status(200).render('admin-setup', { error: 'Parol kamida 4 belgidan iborat bo’lsin' });
    }
    if (password !== confirm) {
      return res.status(200).render('admin-setup', { error: 'Parollar mos kelmadi' });
    }
    setSetting(db, 'admin_username', (username || 'admin').trim() || 'admin');
    setSetting(db, 'admin_password_hash', hashPassword(password));
    req.session.isAdmin = true;
    res.redirect('/admin');
  });

  // --- Auth ---
  router.get('/login', (req, res) => {
    if (!isAdminConfigured(db)) return res.redirect('/admin/setup');
    res.render('admin-login', { error: null });
  });

  router.post('/login', (req, res) => {
    const { username, password } = req.body;
    // Read current credentials from settings (so a changed password works).
    const storedUser = getSetting(db, 'admin_username', options.adminUsername);
    const storedHash = getSetting(db, 'admin_password_hash', options.adminPasswordHash);
    const ok = username === storedUser && verifyPassword(password || '', storedHash);
    if (ok) {
      req.session.isAdmin = true;
      return res.redirect('/admin');
    }
    return res.status(200).render('admin-login', { error: 'Login yoki parol xato' });
  });

  router.post('/logout', (req, res) => {
    req.session.destroy(() => res.redirect('/admin/login'));
  });

  // Everything below requires auth.
  router.use(requireAdminAuth);

  // Temporary diagnostic: awaits the Telegram call synchronously and
  // reports the exact result in the HTTP response, so the outcome doesn't
  // depend on reading server logs. Safe to remove once Telegram delivery
  // is confirmed working in production.
  router.get('/debug/telegram-test', async (req, res) => {
    const token = process.env.TELEGRAM_BOT_TOKEN;
    const chatId = process.env.TELEGRAM_CHAT_ID;
    if (!token || !chatId) return res.json({ configured: false });
    try {
      const r = await fetch(`https://api.telegram.org/bot${token}/sendMessage`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ chat_id: chatId, text: 'Diagnostika: sinov xabari.' }),
        signal: AbortSignal.timeout(15000),
      });
      const body = await r.text();
      return res.json({ configured: true, ok: r.ok, status: r.status, body });
    } catch (err) {
      return res.json({
        configured: true,
        ok: false,
        errorName: err.name,
        errorMessage: err.message,
        cause: err.cause ? String(err.cause) : null,
      });
    }
  });

  // --- Dashboard ---
  router.get('/', (req, res) => {
    const employees = db.prepare(`
      SELECT e.*, c.status AS consent_status, c.token AS consent_token, c.consented_at,
             (SELECT MAX(recorded_at) FROM locations l WHERE l.employee_id = e.id) AS last_seen
      FROM employees e
      LEFT JOIN consents c ON c.employee_id = e.id
      ORDER BY e.created_at DESC
    `).all();
    res.render('admin-dashboard', { employees, baseUrl: `${req.protocol}://${req.get('host')}` });
  });

  // --- Create employee + consent + SMS ---
  router.post('/employees', (req, res) => {
    const { name, phone, position } = req.body;
    const now = new Date().toISOString();
    const { lastInsertRowid: employeeId } = db.prepare(
      'INSERT INTO employees (name, phone, position, created_at) VALUES (?, ?, ?, ?)'
    ).run(name, phone, position || null, now);

    const token = crypto.randomUUID();
    db.prepare(
      'INSERT INTO consents (employee_id, token, status) VALUES (?, ?, ?)'
    ).run(employeeId, token, 'pending');

    const consentUrl = `${req.protocol}://${req.get('host')}/consent/${token}`;
    const message = renderConsentMessage(getConsentTemplate(db), {
      name,
      link: consentUrl,
    });
    sendSms(phone, message);

    res.redirect('/admin');
  });

  // --- Settings: change password & edit consent message ---
  router.get('/settings', (req, res) => {
    res.render('admin-settings', {
      template: getConsentTemplate(db),
      trackingTitle: getTrackingTitle(db),
      consentPageText: getConsentPageText(db),
      message: req.query.msg || null,
      error: req.query.err || null,
    });
  });

  router.post('/settings/password', (req, res) => {
    const { current_password, new_password } = req.body;
    const storedHash = getSetting(db, 'admin_password_hash', options.adminPasswordHash);
    if (!verifyPassword(current_password || '', storedHash)) {
      return res.status(200).render('admin-settings', {
        template: getConsentTemplate(db),
        trackingTitle: getTrackingTitle(db),
      consentPageText: getConsentPageText(db),
        message: null,
        error: 'Joriy parol noto’g’ri',
      });
    }
    if (!new_password || new_password.length < 4) {
      return res.status(200).render('admin-settings', {
        template: getConsentTemplate(db),
        trackingTitle: getTrackingTitle(db),
      consentPageText: getConsentPageText(db),
        message: null,
        error: 'Yangi parol kamida 4 belgidan iborat bo’lsin',
      });
    }
    setSetting(db, 'admin_password_hash', hashPassword(new_password));
    res.redirect('/admin/settings?msg=' + encodeURIComponent('Parol o’zgartirildi'));
  });

  router.post('/settings/message', (req, res) => {
    const { template } = req.body;
    if (!template || !template.includes('{link}')) {
      return res.status(200).render('admin-settings', {
        template: template || getConsentTemplate(db),
        trackingTitle: getTrackingTitle(db),
      consentPageText: getConsentPageText(db),
        message: null,
        error: 'Matnda {link} bo’lishi shart (havola shu yerga qo’yiladi)',
      });
    }
    setSetting(db, 'consent_message_template', template);
    res.redirect('/admin/settings?msg=' + encodeURIComponent('Matn saqlandi'));
  });

  router.post('/settings/consent-page', (req, res) => {
    const text = (req.body.text || '').trim();
    if (!text) {
      return res.status(200).render('admin-settings', {
        template: getConsentTemplate(db),
        trackingTitle: getTrackingTitle(db),
        consentPageText: text || getConsentPageText(db),
        message: null,
        error: 'Matn bo’sh bo’lmasligi kerak',
      });
    }
    setSetting(db, 'consent_page_text', text);
    res.redirect('/admin/settings?msg=' + encodeURIComponent('Rozilik sahifasi matni saqlandi'));
  });

  router.post('/settings/tracking-title', (req, res) => {
    const title = (req.body.title || '').trim();
    if (!title) {
      return res.status(200).render('admin-settings', {
        template: getConsentTemplate(db),
        trackingTitle: getTrackingTitle(db),
      consentPageText: getConsentPageText(db),
        message: null,
        error: 'Matn bo’sh bo’lmasligi kerak',
      });
    }
    setSetting(db, 'tracking_title', title);
    res.redirect('/admin/settings?msg=' + encodeURIComponent('Bildirishnoma matni saqlandi'));
  });

  // --- Zone editing ---
  router.get('/employees/:id/zone', (req, res) => {
    const employee = db.prepare('SELECT * FROM employees WHERE id = ?').get(req.params.id);
    if (!employee) return res.status(404).send('Topilmadi');
    const zone = db.prepare('SELECT * FROM zones WHERE employee_id = ?').get(req.params.id);
    res.render('admin-zone', { employee, zone });
  });

  // --- Map ---
  router.get('/map', (req, res) => {
    const employees = db.prepare(`
      SELECT e.id, e.name, e.phone, e.position,
             l.lat, l.lng, l.recorded_at,
             z.center_lat, z.center_lng, z.radius_m
      FROM employees e
      LEFT JOIN locations l
        ON l.id = (SELECT id FROM locations WHERE employee_id = e.id ORDER BY recorded_at DESC LIMIT 1)
      LEFT JOIN zones z ON z.employee_id = e.id
      ORDER BY e.name ASC
    `).all();
    res.render('admin-map', { employees });
  });

  // --- Alerts ---
  router.get('/alerts', (req, res) => {
    const alerts = db.prepare(`
      SELECT a.*, e.name AS employee_name
      FROM alerts a
      JOIN employees e ON e.id = a.employee_id
      ORDER BY a.created_at DESC
    `).all();
    res.render('admin-alerts', { alerts });
  });

  router.post('/alerts/:id/resolve', (req, res) => {
    db.prepare('UPDATE alerts SET resolved = 1 WHERE id = ?').run(req.params.id);
    res.redirect('/admin/alerts');
  });

  // --- Named areas (shared, admin-defined; distinct from each employee's
  // single personal "allowed work zone" below) ---
  router.get('/areas', (req, res) => {
    const areas = db.prepare('SELECT * FROM named_zones ORDER BY name ASC').all();
    res.render('admin-areas', { areas });
  });

  router.post('/areas', (req, res) => {
    const { name, center_lat, center_lng, radius_m } = req.body;
    db.prepare(
      'INSERT INTO named_zones (name, center_lat, center_lng, radius_m, created_at) VALUES (?, ?, ?, ?, ?)'
    ).run(name, Number(center_lat), Number(center_lng), Number(radius_m), new Date().toISOString());
    res.redirect('/admin/areas');
  });

  router.post('/areas/:id/delete', (req, res) => {
    db.prepare('DELETE FROM named_zones WHERE id = ?').run(req.params.id);
    res.redirect('/admin/areas');
  });

  // --- Statistics: which named areas each employee has visited, and for how long ---
  router.get('/stats', (req, res) => {
    const visits = db.prepare(`
      SELECT v.*, e.name AS employee_name, nz.name AS zone_name
      FROM zone_visits v
      JOIN employees e ON e.id = v.employee_id
      LEFT JOIN named_zones nz ON nz.id = v.named_zone_id
      ORDER BY v.entered_at DESC
    `).all();
    res.render('admin-stats', { visits });
  });

  // Revokes consent so the next status check the native app makes will stop
  // it. There is no employee-facing control to stop tracking — this is the
  // only off switch, and it is admin-only.
  router.post('/employees/:id/stop-tracking', (req, res) => {
    const employeeId = Number(req.params.id);
    db.prepare("UPDATE consents SET status = 'pending', consented_at = NULL WHERE employee_id = ?")
      .run(employeeId);
    db.prepare(
      'INSERT INTO alerts (employee_id, type, details, created_at, resolved) VALUES (?, ?, ?, ?, 0)'
    ).run(employeeId, 'tracking_stopped_by_admin', "Admin tomonidan kuzatuv to'xtatildi", new Date().toISOString());
    res.redirect('/admin');
  });

  // Deletes the employee and every row of theirs across the app (consents,
  // locations, zone, alerts, zone visits). named_zones is admin-defined
  // shared data, not per-employee, so it's untouched.
  router.post('/employees/:id/delete', (req, res) => {
    const employeeId = Number(req.params.id);
    db.prepare('DELETE FROM zone_visits WHERE employee_id = ?').run(employeeId);
    db.prepare('DELETE FROM alerts WHERE employee_id = ?').run(employeeId);
    db.prepare('DELETE FROM locations WHERE employee_id = ?').run(employeeId);
    db.prepare('DELETE FROM zones WHERE employee_id = ?').run(employeeId);
    db.prepare('DELETE FROM consents WHERE employee_id = ?').run(employeeId);
    db.prepare('DELETE FROM employees WHERE id = ?').run(employeeId);
    res.redirect('/admin');
  });

  router.post('/employees/:id/zone', (req, res) => {
    const { center_lat, center_lng, radius_m, work_start, work_end } = req.body;
    db.prepare(`
      INSERT INTO zones (employee_id, center_lat, center_lng, radius_m, work_start, work_end)
      VALUES (@id, @lat, @lng, @radius, @start, @end)
      ON CONFLICT(employee_id) DO UPDATE SET
        center_lat = @lat, center_lng = @lng, radius_m = @radius,
        work_start = @start, work_end = @end
    `).run({
      id: Number(req.params.id),
      lat: Number(center_lat),
      lng: Number(center_lng),
      radius: Number(radius_m),
      start: work_start,
      end: work_end,
    });
    res.redirect('/admin');
  });

  return router;
}

module.exports = { adminRoutes };

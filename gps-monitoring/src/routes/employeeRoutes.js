const express = require('express');
const { runAnomalyChecks } = require('../anomalyRunner');
const { trackZoneVisits } = require('../zoneVisits');
const { getTrackingTitle, getConsentPageText, renderConsentPageText } = require('../settings');
const { sendTelegram } = require('../telegram');

function employeeRoutes(db) {
  const router = express.Router();

  const findConsent = (token) =>
    db.prepare('SELECT * FROM consents WHERE token = ?').get(token);

  // Show consent screen (pending) or tracking screen (consented).
  router.get('/:token', (req, res) => {
    const consent = findConsent(req.params.token);
    if (!consent) return res.status(404).send('Topilmadi');

    const employee = db.prepare('SELECT * FROM employees WHERE id = ?').get(consent.employee_id);
    if (consent.status === 'consented') {
      return res.render('consent-tracking', {
        token: req.params.token,
        employee,
        trackingTitle: getTrackingTitle(db),
      });
    }
    const paragraphs = renderConsentPageText(getConsentPageText(db), {
      name: employee.name,
      position: employee.position,
    });
    return res.render('consent-pending', { token: req.params.token, employee, paragraphs });
  });

  // Record consent.
  router.post('/:token', async (req, res) => {
    const consent = findConsent(req.params.token);
    if (!consent) return res.status(404).send('Topilmadi');

    if (consent.status === 'pending') {
      db.prepare('UPDATE consents SET status = ?, consented_at = ? WHERE token = ?')
        .run('consented', new Date().toISOString(), req.params.token);
      const employee = db.prepare('SELECT name FROM employees WHERE id = ?').get(consent.employee_id);
      // Awaited (not fire-and-forget): sent before the response finishes,
      // since an unawaited call never completes on Render's free tier
      // once the response is already out.
      await sendTelegram(`✅ Yangi rozilik: ${employee.name} kuzatuvga rozi bo'ldi`);
    }
    return res.redirect(`/consent/${req.params.token}`);
  });

  // Accept a batch of queued locations.
  router.post('/:token/locations', async (req, res) => {
    const consent = findConsent(req.params.token);
    if (!consent) return res.status(404).send('Topilmadi');
    if (consent.status !== 'consented') return res.status(403).send('Rozilik berilmagan');

    const points = req.body && req.body.points;
    if (!Array.isArray(points) || points.length === 0) {
      return res.status(400).json({ error: 'points array required' });
    }
    for (const p of points) {
      const latOk = typeof p.lat === 'number' && Number.isFinite(p.lat);
      const lngOk = typeof p.lng === 'number' && Number.isFinite(p.lng);
      const timeOk = p.recorded_at && !Number.isNaN(new Date(p.recorded_at).getTime());
      if (!latOk || !lngOk || !timeOk) {
        return res.status(400).json({ error: 'invalid point' });
      }
    }

    const sorted = [...points].sort(
      (a, b) => new Date(a.recorded_at) - new Date(b.recorded_at)
    );
    const insertLocation = db.prepare(
      'INSERT INTO locations (employee_id, lat, lng, recorded_at) VALUES (?, ?, ?, ?)'
    );
    for (const p of sorted) {
      insertLocation.run(consent.employee_id, p.lat, p.lng, p.recorded_at);
      const point = { lat: p.lat, lng: p.lng, recorded_at: p.recorded_at };
      await runAnomalyChecks(db, consent.employee_id, point);
      trackZoneVisits(db, consent.employee_id, point);
    }
    return res.status(204).end();
  });

  // Lightweight status check the native app polls to decide whether it
  // should keep tracking. This is the ONLY way tracking stops once started —
  // the app exposes no "stop" control to the employee; only an admin action
  // that changes this status (e.g. revoking consent) ends it.
  router.get('/:token/status', (req, res) => {
    const consent = findConsent(req.params.token);
    if (!consent) return res.status(404).send('Topilmadi');
    return res.status(200).json({ status: consent.status });
  });

  // A blank message panel the employee reaches by tapping the tracking
  // notification: just a textarea and a send button, nothing else (no
  // banner, no map, no admin UI). Submitted messages land in the admin's
  // Signallar list as an 'employee_message' alert.
  router.get('/:token/message', (req, res) => {
    const consent = findConsent(req.params.token);
    if (!consent) return res.status(404).send('Topilmadi');
    if (consent.status !== 'consented') return res.status(403).send('Rozilik berilmagan');
    return res.render('employee-message', { token: req.params.token });
  });

  router.post('/:token/message', async (req, res) => {
    const consent = findConsent(req.params.token);
    if (!consent) return res.status(404).send('Topilmadi');
    if (consent.status !== 'consented') return res.status(403).send('Rozilik berilmagan');

    const message = (req.body && req.body.message || '').trim();
    if (!message) {
      return res.status(400).json({ error: 'message is required' });
    }
    db.prepare(
      'INSERT INTO alerts (employee_id, type, details, created_at, resolved) VALUES (?, ?, ?, ?, 0)'
    ).run(consent.employee_id, 'employee_message', message, new Date().toISOString());
    const employee = db.prepare('SELECT name FROM employees WHERE id = ?').get(consent.employee_id);
    await sendTelegram(`💬 Xabar — ${employee.name}: ${message}`);
    return res.status(204).end();
  });

  return router;
}

module.exports = { employeeRoutes };

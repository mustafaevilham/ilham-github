const { sendTelegram } = require('./telegram');
const { getSetting, setSetting } = require('./settings');

// Asia/Tashkent is UTC+5 year-round (no DST) — same convention as
// anomaly.js's isOutsideWorkHours.
const TZ_OFFSET_MINUTES = 300;

function toLocal(date) {
  return new Date(date.getTime() + TZ_OFFSET_MINUTES * 60000);
}

// The reporting window for `now`'s local calendar day: 09:00 local (when
// tracking is meant to start) through `now` itself.
function reportWindow(now) {
  const local = toLocal(now);
  const startLocal = new Date(Date.UTC(
    local.getUTCFullYear(), local.getUTCMonth(), local.getUTCDate(), 9, 0, 0
  ));
  const start = new Date(startLocal.getTime() - TZ_OFFSET_MINUTES * 60000);
  return { start: start.toISOString(), end: now.toISOString() };
}

function overlapMs(aStart, aEnd, bStart, bEnd) {
  return Math.max(0, Math.min(aEnd, bEnd) - Math.max(aStart, bStart));
}

// Minutes of named-zone time within [windowStart, windowEnd], summed per
// zone, for one employee. An open visit (left_at IS NULL — still inside)
// counts up to windowEnd.
function buildEmployeeReport(db, employeeId, windowStart, windowEnd) {
  const employee = db.prepare('SELECT name FROM employees WHERE id = ?').get(employeeId);
  const windowStartMs = new Date(windowStart).getTime();
  const windowEndMs = new Date(windowEnd).getTime();

  const visits = db.prepare(`
    SELECT v.entered_at, v.left_at, nz.name AS zone_name
    FROM zone_visits v
    JOIN named_zones nz ON nz.id = v.named_zone_id
    WHERE v.employee_id = ? AND v.entered_at <= ?
      AND (v.left_at IS NULL OR v.left_at >= ?)
  `).all(employeeId, windowEnd, windowStart);

  const minutesByZone = new Map();
  for (const v of visits) {
    const enter = new Date(v.entered_at).getTime();
    const leave = v.left_at ? new Date(v.left_at).getTime() : windowEndMs;
    const ms = overlapMs(enter, leave, windowStartMs, windowEndMs);
    if (ms <= 0) continue;
    minutesByZone.set(v.zone_name, (minutesByZone.get(v.zone_name) || 0) + Math.round(ms / 60000));
  }

  const hasActivity = !!db.prepare(
    'SELECT 1 FROM locations WHERE employee_id = ? AND recorded_at >= ? AND recorded_at <= ? LIMIT 1'
  ).get(employeeId, windowStart, windowEnd);

  return {
    employeeName: employee.name,
    zones: [...minutesByZone.entries()].map(([name, minutes]) => ({ name, minutes })),
    hasActivity,
  };
}

function formatDuration(minutes) {
  const h = Math.floor(minutes / 60);
  const m = minutes % 60;
  return h > 0 ? `${h} soat ${m} daqiqa` : `${m} daqiqa`;
}

function formatReport(reports, label) {
  let text = `📊 ${label} hisobot (soat 09:00 dan hozirgacha)`;
  for (const r of reports) {
    text += `\n\n👤 ${r.employeeName}`;
    if (!r.hasActivity) {
      text += ": bugun joylashuv ma'lumoti yo'q";
      continue;
    }
    if (r.zones.length === 0) {
      text += ": belgilangan hududlarga tashrif qayd etilmadi";
    } else {
      for (const z of r.zones) {
        text += `\n   • ${z.name}: ${formatDuration(z.minutes)}`;
      }
    }
  }
  return text;
}

async function sendDailyReport(db, now, label) {
  const { start, end } = reportWindow(now);
  const employees = db.prepare(`
    SELECT e.id FROM employees e
    JOIN consents c ON c.employee_id = e.id AND c.status = 'consented'
  `).all();
  if (employees.length === 0) return;
  const reports = employees.map((e) => buildEmployeeReport(db, e.id, start, end));
  await sendTelegram(formatReport(reports, label));
}

const SLOTS = [
  { hour: 14, settingKey: 'last_report_14_date', label: '14:00' },
  { hour: 23, settingKey: 'last_report_23_date', label: '23:00' },
];

// Call periodically (e.g. every minute, like sweepSignalLoss). Fires each
// slot at most once per local calendar day; a few minutes of tolerance
// after the hour covers interval-timer drift without needing exact-minute
// alignment.
async function runScheduledReports(db, now = new Date()) {
  const local = toLocal(now);
  const dateKey = local.toISOString().slice(0, 10);
  const hour = local.getUTCHours();

  for (const slot of SLOTS) {
    // "hour >= slot.hour" rather than an exact-minute match: tolerates the
    // process having been asleep/unreachable right at the scheduled time
    // (e.g. Render's free tier between requests) by catching up as soon as
    // it's next awake, instead of missing the slot for the whole day.
    if (hour < slot.hour) continue;
    if (getSetting(db, slot.settingKey, null) === dateKey) continue;
    await sendDailyReport(db, now, slot.label);
    setSetting(db, slot.settingKey, dateKey);
  }
}

module.exports = { reportWindow, buildEmployeeReport, runScheduledReports };

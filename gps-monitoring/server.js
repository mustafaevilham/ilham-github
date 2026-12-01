const { createDb, remoteConfigFromEnv } = require('./src/db');
const { createApp } = require('./src/app');
const { sweepSignalLoss } = require('./src/anomalyRunner');
const { runScheduledReports } = require('./src/reportRunner');

const port = Number(process.env.PORT) || 3000;
const adminUsername = process.env.ADMIN_USERNAME || 'admin';
const sessionSecret = process.env.SESSION_SECRET || require('crypto').randomBytes(32).toString('hex');
const dbPath = process.env.DB_PATH || './data/app.db';

// No password is read from the environment: on first run the app shows a
// setup screen where the operator chooses their own admin password. This is
// deterministic (always first-run setup on a fresh database) and never puts a
// password in the repo or relies on a hosting env var the operator can't read.
const remote = remoteConfigFromEnv(process.env);
const db = createDb(dbPath, remote);
console.log(
  remote
    ? 'Database: Turso (data is kept across restarts)'
    : 'Database: local file (data is LOST when a free host restarts; set TURSO_DATABASE_URL and TURSO_AUTH_TOKEN)'
);
const app = createApp(db, {
  adminUsername,
  adminPasswordHash: undefined,
  sessionSecret,
});

// Proactively detect employees who have gone dark during work hours.
const SWEEP_INTERVAL_MS = 2 * 60 * 1000; // every 2 minutes
const sweepTimer = setInterval(() => {
  try {
    sweepSignalLoss(db, new Date());
  } catch (err) {
    console.error('signal-loss sweep failed:', err);
  }
}, SWEEP_INTERVAL_MS);
sweepTimer.unref(); // don't keep the process alive just for the sweep

// Daily per-employee Telegram reports at 14:00 and 23:00 (Asia/Tashkent).
// The app itself runs around the clock; only report *sending* is scheduled.
const REPORT_CHECK_INTERVAL_MS = 60 * 1000; // every minute
const reportTimer = setInterval(() => {
  try {
    runScheduledReports(db, new Date());
  } catch (err) {
    console.error('scheduled report failed:', err);
  }
}, REPORT_CHECK_INTERVAL_MS);
reportTimer.unref();

app.listen(port, () => {
  console.log(`listening on ${port}`);
});

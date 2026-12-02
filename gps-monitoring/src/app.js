const path = require('path');
const express = require('express');
const session = require('express-session');
const { employeeRoutes } = require('./routes/employeeRoutes');
const { adminRoutes } = require('./routes/adminRoutes');
const { ensureAdminSeed } = require('./settings');
const { formatTashkentTime } = require('./formatTime');

function createApp(db, options) {
  // Seed the admin credentials into the DB settings on first boot so they can
  // be changed at runtime. On later boots this never overwrites a changed one.
  ensureAdminSeed(db, {
    username: options.adminUsername,
    passwordHash: options.adminPasswordHash,
  });

  const app = express();

  // Available in every EJS view as formatTime(iso) — always renders in
  // Asia/Tashkent local time, not the server container's own timezone.
  app.locals.formatTime = formatTashkentTime;

  app.set('view engine', 'ejs');
  app.set('views', path.join(__dirname, '..', 'views'));

  app.use(express.urlencoded({ extended: true }));
  app.use(express.json());
  app.use('/static', express.static(path.join(__dirname, '..', 'public')));
  app.use(session({
    secret: options.sessionSecret,
    resave: false,
    saveUninitialized: false,
    cookie: { httpOnly: true },
  }));

  // Public landing page at the root — also the entry point PWA/APK packaging
  // tools (PWABuilder) read the manifest from.
  app.get('/', (req, res) => {
    res.render('landing');
  });

  app.get('/health', (req, res) => {
    res.status(200).json({ ok: true });
  });

  // Serve the service worker from the root so its scope covers the whole app
  // (a SW under /static/ could only control /static/). Enables PWA install.
  app.get('/sw.js', (req, res) => {
    res.set('Content-Type', 'application/javascript');
    res.set('Service-Worker-Allowed', '/');
    res.sendFile(path.join(__dirname, '..', 'public', 'sw.js'));
  });

  app.use('/consent', employeeRoutes(db));
  app.use('/admin', adminRoutes(db, options));

  return app;
}

module.exports = { createApp };

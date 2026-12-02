const test = require('node:test');
const assert = require('node:assert');
const { createDb } = require('../src/db');
const {
  getSetting, setSetting, ensureAdminSeed,
  getConsentTemplate, renderConsentMessage, DEFAULT_CONSENT_TEMPLATE,
  getTrackingTitle, DEFAULT_TRACKING_TITLE,
  getConsentPageText, renderConsentPageText, DEFAULT_CONSENT_PAGE_TEXT,
} = require('../src/settings');

test('getSetting returns the fallback when the key is absent, stored value when present', () => {
  const db = createDb(':memory:');
  assert.strictEqual(getSetting(db, 'missing', 'fallback'), 'fallback');
  setSetting(db, 'missing', 'now-set');
  assert.strictEqual(getSetting(db, 'missing', 'fallback'), 'now-set');
});

test('setSetting upserts (second write replaces the first)', () => {
  const db = createDb(':memory:');
  setSetting(db, 'k', 'v1');
  setSetting(db, 'k', 'v2');
  assert.strictEqual(getSetting(db, 'k', null), 'v2');
});

test('ensureAdminSeed seeds only when no admin exists, and never overwrites a changed password', () => {
  const db = createDb(':memory:');
  ensureAdminSeed(db, { username: 'admin', passwordHash: 'hash-A' });
  assert.strictEqual(getSetting(db, 'admin_username', null), 'admin');
  assert.strictEqual(getSetting(db, 'admin_password_hash', null), 'hash-A');

  // simulate the admin changing their password
  setSetting(db, 'admin_password_hash', 'hash-B');
  // a later boot must NOT clobber it back to the env seed
  ensureAdminSeed(db, { username: 'admin', passwordHash: 'hash-A' });
  assert.strictEqual(getSetting(db, 'admin_password_hash', null), 'hash-B');
});

test('getConsentTemplate returns the default when unset, the stored one when set', () => {
  const db = createDb(':memory:');
  assert.strictEqual(getConsentTemplate(db), DEFAULT_CONSENT_TEMPLATE);
  setSetting(db, 'consent_message_template', 'Salom {name}, havola: {link}');
  assert.strictEqual(getConsentTemplate(db), 'Salom {name}, havola: {link}');
});

test('renderConsentMessage replaces {name} and {link} placeholders (all occurrences)', () => {
  const out = renderConsentMessage('{name}, {name}! Havola: {link}', {
    name: 'Jasur', link: 'http://x/consent/abc',
  });
  assert.strictEqual(out, 'Jasur, Jasur! Havola: http://x/consent/abc');
});

test('getTrackingTitle returns the default when unset, the stored one when set', () => {
  const db = createDb(':memory:');
  assert.strictEqual(getTrackingTitle(db), DEFAULT_TRACKING_TITLE);
  setSetting(db, 'tracking_title', 'Kuzatuv ishlamoqda');
  assert.strictEqual(getTrackingTitle(db), 'Kuzatuv ishlamoqda');
});

test('getConsentPageText returns the default when unset, the stored one when set', () => {
  const db = createDb(':memory:');
  assert.strictEqual(getConsentPageText(db), DEFAULT_CONSENT_PAGE_TEXT);
  setSetting(db, 'consent_page_text', 'Salom {name}{position}!');
  assert.strictEqual(getConsentPageText(db), 'Salom {name}{position}!');
});

test('renderConsentPageText fills {name}/{position} (escaped) and splits on blank lines into paragraphs', () => {
  const out = renderConsentPageText('Salom {name}{position}.\n\nIkkinchi paragraf.', {
    name: 'Jasur', position: 'haydovchi',
  });
  assert.deepStrictEqual(out, ['Salom Jasur (haydovchi).', 'Ikkinchi paragraf.']);
});

test('renderConsentPageText omits the position suffix when there is no position', () => {
  const out = renderConsentPageText('Salom {name}{position}.', { name: 'Jasur', position: null });
  assert.deepStrictEqual(out, ['Salom Jasur.']);
});

test('renderConsentPageText HTML-escapes the employee name and position', () => {
  const out = renderConsentPageText('Salom {name}{position}.', {
    name: '<script>', position: '<b>x</b>',
  });
  assert.deepStrictEqual(out, ['Salom &lt;script&gt; (&lt;b&gt;x&lt;/b&gt;).']);
});

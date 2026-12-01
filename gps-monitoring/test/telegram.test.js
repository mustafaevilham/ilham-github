const test = require('node:test');
const assert = require('node:assert');
const { sendTelegram } = require('../src/telegram');

test('sendTelegram logs the message when no bot token/chat id are set', () => {
  const savedToken = process.env.TELEGRAM_BOT_TOKEN;
  const savedChatId = process.env.TELEGRAM_CHAT_ID;
  delete process.env.TELEGRAM_BOT_TOKEN;
  delete process.env.TELEGRAM_CHAT_ID;
  const lines = [];
  const originalLog = console.log;
  console.log = (line) => lines.push(line);
  try {
    sendTelegram('Yangi rozilik: Jasur');
  } finally {
    console.log = originalLog;
    if (savedToken !== undefined) process.env.TELEGRAM_BOT_TOKEN = savedToken;
    if (savedChatId !== undefined) process.env.TELEGRAM_CHAT_ID = savedChatId;
  }
  assert.strictEqual(lines.length, 1);
  assert.match(lines[0], /Yangi rozilik: Jasur/);
});

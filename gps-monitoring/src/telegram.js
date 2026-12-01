// Telegram notifications to the admin — new consent, corruption reports, and
// anomaly alerts. Configured via TELEGRAM_BOT_TOKEN + TELEGRAM_CHAT_ID env
// vars; without them, the message is logged to the console instead
// (development / unconfigured), same fallback pattern as sms.js.
function sendTelegram(message) {
  const token = process.env.TELEGRAM_BOT_TOKEN;
  const chatId = process.env.TELEGRAM_CHAT_ID;
  if (!token || !chatId) {
    console.log(`[Telegram] ${message}`);
    return;
  }
  fetch(`https://api.telegram.org/bot${token}/sendMessage`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ chat_id: chatId, text: message }),
    signal: AbortSignal.timeout(10000),
  }).then((res) => {
    if (!res.ok) {
      res.text().then((body) => console.error('Telegram API rejected the message:', res.status, body));
    }
  }).catch((err) => {
    // Never lose the message: fall back to logging it if Telegram fails.
    console.error('Telegram notify failed, falling back to log:', err.message, err.cause || '');
    console.log(`[Telegram] ${message}`);
  });
}

module.exports = { sendTelegram };

// Telegram notifications to the admin — new consent, corruption reports, and
// anomaly alerts. Configured via TELEGRAM_BOT_TOKEN + TELEGRAM_CHAT_ID env
// vars; without them, the message is logged to the console instead
// (development / unconfigured), same fallback pattern as sms.js.
//
// Returns a promise. Callers that fire from inside an HTTP request handler
// MUST await it (or at least not let the response finish first): Render's
// free tier appears to suspend the process once a request's response has
// been sent and nothing else is pending, which silently kills an
// unawaited fetch before it ever resolves. Callers with no request to tie
// to (the scheduled report sweep) can let the promise run — there's
// nothing to await it against anyway.
async function sendTelegram(message) {
  const token = process.env.TELEGRAM_BOT_TOKEN;
  const chatId = process.env.TELEGRAM_CHAT_ID;
  if (!token || !chatId) {
    console.log(`[Telegram] ${message}`);
    return;
  }
  try {
    const res = await fetch(`https://api.telegram.org/bot${token}/sendMessage`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ chat_id: chatId, text: message }),
      signal: AbortSignal.timeout(10000),
    });
    if (!res.ok) {
      console.error('Telegram API rejected the message:', res.status, await res.text());
    }
  } catch (err) {
    // Never lose the message: fall back to logging it if Telegram fails.
    console.error('Telegram notify failed, falling back to log:', err.message, err.cause || '');
    console.log(`[Telegram] ${message}`);
  }
}

module.exports = { sendTelegram };

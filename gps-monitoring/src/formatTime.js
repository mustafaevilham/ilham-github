// Renders a timestamp for the admin to read, always in Asia/Tashkent local
// time — regardless of what timezone the server process itself runs in
// (Render's containers run UTC). Used from EJS views, where
// `new Date(iso).toLocaleString()` would otherwise render in the server's
// timezone (UTC), silently showing times 5 hours off from Tashkent.
function formatTashkentTime(iso) {
  if (!iso) return null;
  return new Date(iso).toLocaleString('uz-UZ', { timeZone: 'Asia/Tashkent' });
}

module.exports = { formatTashkentTime };

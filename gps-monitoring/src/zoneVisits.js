const { haversineDistanceMeters } = require('./anomaly');

// For every admin-defined named zone, record when an employee enters it
// (open a zone_visits row) and when they leave it (close the row with
// left_at). Overlapping zones are tracked independently — an employee can be
// "inside" more than one named zone at once.
function trackZoneVisits(db, employeeId, point) {
  const namedZones = db.prepare('SELECT * FROM named_zones').all();
  if (namedZones.length === 0) return;

  const openVisits = db.prepare(
    'SELECT * FROM zone_visits WHERE employee_id = ? AND left_at IS NULL'
  ).all(employeeId);
  const openByZoneId = new Map(openVisits.map((v) => [v.named_zone_id, v]));

  const closeVisit = db.prepare('UPDATE zone_visits SET left_at = ? WHERE id = ?');
  const openVisit = db.prepare(
    'INSERT INTO zone_visits (employee_id, named_zone_id, entered_at, left_at) VALUES (?, ?, ?, NULL)'
  );

  for (const zone of namedZones) {
    const distance = haversineDistanceMeters(point.lat, point.lng, zone.center_lat, zone.center_lng);
    const inside = distance <= zone.radius_m;
    const currentlyOpen = openByZoneId.get(zone.id);

    if (inside && !currentlyOpen) {
      openVisit.run(employeeId, zone.id, point.recorded_at);
    } else if (!inside && currentlyOpen) {
      closeVisit.run(point.recorded_at, currentlyOpen.id);
    }
  }
}

module.exports = { trackZoneVisits };

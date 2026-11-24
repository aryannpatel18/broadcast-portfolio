const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

// "2026-11-02" -> "02 Nov 2026" (no timezone shifts). Non-breaking spaces: a date never wraps (Aryan, 24 Nov 2026).
export function fmtDate(iso) {
  const [y, m, d] = iso.split("-");
  return `${d} ${MONTHS[Number(m) - 1]} ${y}`;
}
// "13 Dec 2026 – 17 Dec 2026" shortened: "13–17 Dec 2026", "28 Dec – 03 Jan 2027"; each side never wraps.
export function fmtRange(a, b) {
  if (!b || b === a) return fmtDate(a);
  const [ya, ma, da] = a.split("-"), [yb, mb, db] = b.split("-");
  const M = (m) => MONTHS[Number(m) - 1];
  if (ya === yb && ma === mb) return `${da}–${db} ${M(mb)} ${yb}`;
  if (ya === yb) return `${da} ${M(ma)} – ${db} ${M(mb)} ${yb}`;
  return `${fmtDate(a)} – ${fmtDate(b)}`;
}

export const fmtInt = (n) => n.toLocaleString("en-IN");

// A fixture leaves "Upcoming" once its last day (endDate, else date) has passed (Aryan, 24 Nov 2026):
// "result" when the match is in the data (resultId from the export), else "awaiting" (hidden, counted). Checked live too,
// so a fixture drops off on the day even before the next refresh.
export function fixtureState(f, today = new Date().toISOString().slice(0, 10)) {
  if ((f.endDate || f.date) >= today) return "upcoming";
  return f.resultId ? "result" : "awaiting";
}

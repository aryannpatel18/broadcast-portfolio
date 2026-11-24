const MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

// "2026-11-02" -> "02 Nov 2026" (no timezone shifts)
export function fmtDate(iso) {
  const [y, m, d] = iso.split("-");
  return `${d} ${MONTHS[Number(m) - 1]} ${y}`;
}

export const fmtInt = (n) => n.toLocaleString("en-IN");

// A fixture leaves "Upcoming" once its last day (endDate, else date) has passed (Aryan, 24 Nov 2026):
// "result" when the match is in the data (resultId from the export), else "awaiting" (hidden, counted). Checked live too,
// so a fixture drops off on the day even before the next refresh.
export function fixtureState(f, today = new Date().toISOString().slice(0, 10)) {
  if ((f.endDate || f.date) >= today) return "upcoming";
  return f.resultId ? "result" : "awaiting";
}

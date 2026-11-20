// One small, consistent coverage tag. coverage = clear / gap / unchecked (packs/data.py: coverage).
const LABEL = { clear: "clear", gap: "may be incomplete", unchecked: "not checked" };

export default function Cov({ c, note }) {
  if (!c || !LABEL[c]) return null;
  return <span className={`cov cov-${c}`} title={note || undefined}>{LABEL[c]}</span>;
}

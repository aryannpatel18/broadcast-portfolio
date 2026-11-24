// Coverage tag, now drawn as one dot (docs/declutter-brief.md 2). Kept as a wrapper so every <Cov c note /> becomes a dot.
import { CovDot } from "./Dot.jsx";

export default function Cov({ c, note, toVerify = false }) {
  return <CovDot c={c} note={note} toVerify={toVerify} />;
}

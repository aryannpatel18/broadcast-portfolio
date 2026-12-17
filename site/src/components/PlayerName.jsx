// A player's name as a link to their profile page; plain text when they have none (scripts/export_player_links.py).
import { Link } from "react-router-dom";
import links from "../data/playerLinks.json";

export default function PlayerName({ name, className = "" }) {
  const id = links[name];
  return id ? <Link to={`/players/${id}`} className={`underline underline-offset-4 decoration-1 hover:text-live ${className}`}>{name}</Link>
    : <span className={className}>{name}</span>;
}

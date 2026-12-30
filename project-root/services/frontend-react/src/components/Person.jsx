import { Link } from "react-router-dom";
import { experienceLabel } from "../utils";

const COLORS = ["#ffc4de", "#d4f53c", "#ff9a7d", "#a9c2ff", "#ffd95c", "#9be8cf"];

export function Avatar({ id, name }) {
  const initials = name
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((word) => word[0])
    .join("")
    .toUpperCase();

  return (
    <div className="avatar" style={{ background: COLORS[id % COLORS.length] }} aria-hidden="true">
      {initials}
    </div>
  );
}

export default function Person({ candidate }) {
  return (
    <div className="person">
      <Avatar id={candidate.id} name={candidate.name} />
      <div>
        <h3><Link className="person-link" to={`/candidates/${candidate.id}`}>{candidate.name}</Link></h3>
        <p className="muted">{experienceLabel(candidate.experience)}</p>
      </div>
    </div>
  );
}

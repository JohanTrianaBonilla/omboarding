import { splitSkills } from "../utils";

export default function SkillChips({ skills, max = 8 }) {
  const list = splitSkills(skills);
  if (!list.length) return <p className="muted">Sin habilidades registradas</p>;

  const hidden = list.slice(max);
  return (
    <ul className="chips">
      {list.slice(0, max).map((skill, i) => (
        <li key={`${skill}-${i}`} className="chip">{skill}</li>
      ))}
      {hidden.length > 0 && (
        <li className="chip more" title={hidden.join(", ")}>+{hidden.length}</li>
      )}
    </ul>
  );
}

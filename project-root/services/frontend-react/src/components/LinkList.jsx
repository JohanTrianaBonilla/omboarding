import { splitLinks } from "../utils";
import Icon from "./Icon";

const NAMES = { "linkedin.com": "LinkedIn", "github.com": "GitHub", "gitlab.com": "GitLab", "behance.net": "Behance", "dribbble.com": "Dribbble" };

const parse = (link) => {
  const url = new URL(link);
  const host = url.hostname.replace(/^www\./, "");
  const site = Object.keys(NAMES).find((name) => host === name || host.endsWith(`.${name}`));
  if (!site) return host;
  // github.com/usuario/proyecto: se muestra el nombre del proyecto
  const project = site === "github.com" && url.pathname.split("/").filter(Boolean)[1];
  return project ? `GitHub: ${project}` : NAMES[site];
};

export default function LinkList({ links, max = 10 }) {
  const all = splitLinks(links);
  if (all.length === 0) return null;
  return (
    <ul className="links">
      {all.slice(0, max).map((link) => (
        <li key={link}><a href={link} target="_blank" rel="noreferrer" title={link}><Icon name="link" />{parse(link)}</a></li>
      ))}
      {all.length > max && <li className="muted">+{all.length - max}</li>}
    </ul>
  );
}

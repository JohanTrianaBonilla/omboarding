import { Link, NavLink } from "react-router-dom";
import Icon from "./Icon";

const items = [
  { to: "/", icon: "home", label: "Inicio", hint: "Qué puedes hacer aquí" },
  { to: "/upload", icon: "upload", label: "Subir hojas de vida", hint: "Lee el PDF y crea el candidato" },
  { to: "/candidates", icon: "people", label: "Candidatos", hint: "Ver, editar y eliminar" },
  { to: "/vacancies", icon: "briefcase", label: "Vacantes", hint: "Quién encaja y cómo va el proceso" },
  { to: "/search", icon: "search", label: "Buscar", hint: "Encuentra al perfil que necesitas" },
  { to: "/insights", icon: "spark", label: "Evaluar con IA", hint: "Compara a alguien con una vacante" },
  { to: "/microfrontend", icon: "chart", label: "Resumen", hint: "Totales y habilidades frecuentes" },
];

export default function Navbar() {
  return (
    <aside className="side">
      <Link to="/" className="brand">
        <img src="/icono.svg" alt="" />
        Talento
      </Link>
      <nav className="nav" aria-label="Principal">
        {items.map(({ to, icon, label, hint }) => (
          <NavLink key={to} to={to} end={to === "/"}>
            <Icon name={icon} />
            <b>{label}</b>
            <small>{hint}</small>
          </NavLink>
        ))}
      </nav>
    </aside>
  );
}

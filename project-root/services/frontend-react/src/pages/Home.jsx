import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { getCandidatePage } from "../api/candidatesApi";
import Icon from "../components/Icon";
import Person from "../components/Person";
import SearchBar from "../components/SearchBar";
import SkillChips from "../components/SkillChips";
import { errorMessage } from "../utils";

const steps = [
  { to: "/upload", color: "coral", title: "Sube las hojas de vida", text: "Arrastra los PDFs. El sistema saca solo el nombre, el contacto, las habilidades y la experiencia.", action: "Subir PDF" },
  { to: "/vacancies", color: "lime", title: "Guarda lo que buscas", text: "Escribe la vacante una sola vez. Al instante ves a todos ordenados según lo que encajan.", action: "Ver vacantes" },
  { to: "/insights", color: "pink", title: "Evalúa y contacta", text: "La IA explica fortalezas y brechas, y te ayuda a escribir el mensaje para cada persona.", action: "Evaluar a alguien" },
];

export default function Home() {
  const navigate = useNavigate();
  const [query, setQuery] = useState("");
  const [latest, setLatest] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    getCandidatePage({ page_size: 3 })
      .then((res) => setLatest(res.data.items))
      .catch((err) => setError(errorMessage(err, "No fue posible cargar los candidatos")));
  }, []);

  return (
    <div>
      <section className="hero">
        <div>
          <h1>Encuentra a la persona correcta</h1>
          <p>Convierte un montón de hojas de vida en PDF en una lista de candidatos que puedes buscar, comparar y evaluar.</p>
          <SearchBar
            value={query}
            onChange={setQuery}
            onSubmit={(q) => navigate(`/search?q=${encodeURIComponent(q)}`)}
          />
        </div>
        <div className="sheets" aria-hidden="true">
          <div className="sheet" />
          <div className="sheet" />
          <div className="sheet">
            <div className="face"><Icon name="people" /></div>
            <i style={{ width: "80%", background: "var(--ink)" }} />
            <i />
            <i style={{ width: "62%" }} />
            <span className="match"><Icon name="spark" />Buen perfil</span>
          </div>
        </div>
      </section>

      {error && <p className="notice section" role="alert">{error}</p>}

      <section className="section">
        <div className="section-head"><h2>Cómo funciona</h2></div>
        <ol className="steps">
          {steps.map((step, i) => (
            <li key={step.to} style={{ display: "grid" }}>
              <Link to={step.to} className={`step ${step.color}`}>
                <span className="num">{i + 1}</span>
                <h3>{step.title}</h3>
                <p>{step.text}</p>
                <span className="go">{step.action} <Icon name="arrow" /></span>
              </Link>
            </li>
          ))}
        </ol>
      </section>

      {latest.length > 0 && (
        <section className="section">
          <div className="section-head">
            <h2>Últimos candidatos</h2>
            <Link className="btn ghost small" to="/candidates">Ver todos</Link>
          </div>
          <div className="grid">
            {latest.map((c) => (
              <article key={c.id} className="card candidate">
                <Person candidate={c} />
                <SkillChips skills={c.skills} max={5} />
              </article>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}

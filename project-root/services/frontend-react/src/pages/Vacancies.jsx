import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getVacancies } from "../api/vacanciesApi";
import Icon from "../components/Icon";
import PageHeader from "../components/PageHeader";
import SkillChips from "../components/SkillChips";
import { errorMessage } from "../utils";

export default function Vacancies() {
  const [vacancies, setVacancies] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    getVacancies()
      .then(setVacancies)
      .catch((err) => setError(errorMessage(err, "No fue posible cargar las vacantes")));
  }, []);

  return (
    <div>
      <PageHeader title="Vacantes" description="Escribe una sola vez lo que buscas y reutilízalo: para ver quién encaja, evaluar con IA y llevar el proceso.">
        <Link className="btn" to="/vacancies/new"><Icon name="plus" />Nueva vacante</Link>
      </PageHeader>

      {error && <p className="notice" role="alert">{error}</p>}
      {!vacancies && !error && <p className="loading">Cargando vacantes...</p>}
      {vacancies?.length === 0 && (
        <div className="empty">
          <h2>Todavía no hay vacantes</h2>
          <p>Escríbela, cárgala desde un Word o PDF, o empieza con una plantilla.</p>
          <Link className="btn" to="/vacancies/new"><Icon name="plus" />Crear la primera</Link>
        </div>
      )}

      <div className="grid">
        {vacancies?.map((v) => (
          <article key={v.id} className="card candidate">
            <div>
              <h2><Link className="person-link" to={`/vacancies/${v.id}`}>{v.title}</Link></h2>
              <p className="muted">{v.in_process === 0 ? "Nadie en proceso" : `${v.in_process} en proceso`}</p>
            </div>
            <SkillChips skills={v.skills.join(", ")} max={7} />
            <div className="actions">
              <Link className="btn small" to={`/vacancies/${v.id}`}>Ver quién encaja</Link>
              <Link className="btn ghost small" to={`/vacancies/${v.id}?tab=process`}>Proceso</Link>
            </div>
          </article>
        ))}
      </div>
    </div>
  );
}

import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { getCandidateById, getCandidatePage } from "../api/candidatesApi";
import { evaluateCandidate, getApplication, getVacancies } from "../api/vacanciesApi";
import AiSetup from "../components/AiSetup";
import BlindToggle from "../components/BlindToggle";
import Evaluation from "../components/Evaluation";
import Icon from "../components/Icon";
import PageHeader from "../components/PageHeader";
import { Avatar } from "../components/Person";
import { errorMessage } from "../utils";

export default function Insights() {
  const [params] = useSearchParams();
  const initialCandidate = params.get("candidate");
  const [candidates, setCandidates] = useState(null);
  const [selected, setSelected] = useState(null);
  const [filter, setFilter] = useState("");
  const [vacancies, setVacancies] = useState(null);
  const [vacancyId, setVacancyId] = useState(Number(params.get("vacancy")) || null);
  const [blind, setBlind] = useState(false);
  const [saved, setSaved] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    getVacancies()
      .then(setVacancies)
      .catch((err) => setError(errorMessage(err, "No fue posible cargar las vacantes")));
  }, []);

  useEffect(() => {
    if (!initialCandidate) return;
    getCandidateById(initialCandidate)
      .then((res) => setSelected(res.data))
      .catch(() => {}); // si ya no existe, se elige a otra persona de la lista
  }, [initialCandidate]);

  useEffect(() => {
    let active = true;
    const timer = setTimeout(() => {
      getCandidatePage({ q: filter, page_size: 6 })
        .then((res) => active && setCandidates(res.data.items))
        .catch((err) => active && setError(errorMessage(err, "No fue posible cargar los candidatos")));
    }, filter ? 300 : 0);
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [filter]);

  // Si esta persona ya se evaluó para esta vacante, muestra el resultado sin gastar cupo
  const pair = selected && vacancyId ? `${vacancyId}-${selected.id}` : null;
  useEffect(() => {
    if (!pair) return undefined;
    let active = true;
    const [vacancy, candidate] = pair.split("-");
    getApplication(vacancy, candidate)
      .then((res) => active && res.evaluation && setSaved({ ...res, pair }))
      .catch(() => {});
    return () => {
      active = false;
    };
  }, [pair]);
  const result = saved?.pair === pair ? saved : null;

  // La persona elegida va primero aunque no esté en los resultados del filtro
  const options = [selected, ...(candidates || []).filter((c) => c.id !== selected?.id)].filter(Boolean);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    setSaved(null);
    try {
      setSaved({ ...(await evaluateCandidate(vacancyId, selected.id, blind)), pair });
    } catch (err) {
      setError(errorMessage(err, "No fue posible generar la evaluación"));
    }
    setLoading(false);
  };

  return (
    <div>
      <PageHeader title="Evaluar con IA" description="Elige a una persona y una vacante guardada. La IA explica qué tan bien encaja y qué le falta. Úsalo como apoyo: la decisión es tuya." />
      <AiSetup />

      <div className="evaluate">
        <form className="card" onSubmit={handleSubmit}>
          <fieldset>
            <legend className="label">1. ¿A quién quieres evaluar?</legend>
            <input
              className="input"
              type="search"
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
              placeholder="Buscar por nombre o habilidad"
              aria-label="Buscar candidato"
              style={{ marginTop: 8 }}
            />
            {candidates?.length === 0 && (
              <p className="muted">
                {filter ? "Nadie coincide." : <>No hay candidatos. <Link to="/upload">Sube una hoja de vida</Link>.</>}
              </p>
            )}
            <div className="picker">
              {options.map((c) => (
                <label key={c.id}>
                  <input type="radio" name="candidate" value={c.id} checked={selected?.id === c.id} onChange={() => setSelected(c)} required />
                  <Avatar id={c.id} name={c.name} />
                  {c.name}
                </label>
              ))}
            </div>
          </fieldset>

          <fieldset>
            <legend className="label">2. ¿Para qué vacante?</legend>
            <div className="picker vacancies">
              {vacancies?.map((v) => (
                <label key={v.id}>
                  <input type="radio" name="vacancy" value={v.id} checked={vacancyId === v.id} onChange={() => setVacancyId(v.id)} required />
                  <span>{v.title}<small>{v.skills.slice(0, 5).join(", ")}</small></span>
                </label>
              ))}
            </div>
            <Link className="btn ghost small" to={`/vacancies/new?back=insights${selected ? `&candidate=${selected.id}` : ""}`}>
              <Icon name="plus" />{vacancies?.length === 0 ? "Crear la primera vacante" : "Crear otra vacante"}
            </Link>
          </fieldset>

          <BlindToggle checked={blind} onChange={setBlind} hint="La IA solo recibe habilidades y años de experiencia" />

          <button className="btn" type="submit" disabled={loading || !pair}>
            <Icon name={loading ? "loader" : "spark"} className={loading ? "spin" : ""} />
            {loading ? "Analizando el perfil..." : result ? "Volver a evaluar" : "Evaluar"}
          </button>
        </form>

        <div aria-live="polite">
          {error && <p className="notice" role="alert">{error}</p>}
          {!error && !result && (
            <div className="empty">
              <h2>{loading ? "La IA está leyendo el perfil" : "Aquí verás la evaluación"}</h2>
              <p>{loading ? "Suele tardar unos segundos." : "Resumen, fortalezas, brechas y un puntaje de 1 a 100. Queda guardada en la vacante."}</p>
            </div>
          )}
          {result && (
            <article className="card">
              <Evaluation name={selected.name} score={result.score} text={result.evaluation} blind={result.blind} />
            </article>
          )}
        </div>
      </div>
    </div>
  );
}

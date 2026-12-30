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
import { errorMessage, splitSkills } from "../utils";

export default function Insights() {
  const [params] = useSearchParams();
  const initialCandidate = params.get("candidate");
  const [found, setFound] = useState(null);
  const [searching, setSearching] = useState(false);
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

  const choose = (candidate) => {
    setSelected(candidate);
    setFound(null);
    setFilter("");
  };

  const search = async () => {
    const q = filter.trim();
    if (!q || searching) return;
    setSearching(true);
    setError("");
    try {
      const { data } = await getCandidatePage({ q, page_size: 6 });
      if (data.total === 1) choose(data.items[0]);
      else setFound({ ...data, q });
    } catch (err) {
      setError(errorMessage(err, "No fue posible buscar"));
    }
    setSearching(false);
  };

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
          <div className="field">
            <label className="label" htmlFor="vacancy">1. ¿Para qué vacante?</label>
            <select id="vacancy" className="input" value={vacancyId ?? ""} onChange={(e) => setVacancyId(Number(e.target.value))} required>
              <option value="" disabled>Elige una vacante</option>
              {vacancies?.map((v) => <option key={v.id} value={v.id}>{v.title}</option>)}
            </select>
            <Link className="btn ghost small" to={`/vacancies/new?back=insights${selected ? `&candidate=${selected.id}` : ""}`}>
              <Icon name="plus" />{vacancies?.length === 0 ? "Crear la primera vacante" : "Crear otra vacante"}
            </Link>
          </div>

          {vacancyId && (
            <p className="hint">
              ¿Son muchas personas? <Link to={`/vacancies/${vacancyId}`}>Evalúa de una vez a las que mejor encajan</Link>.
            </p>
          )}

          <fieldset>
            <legend className="label">2. ¿A quién quieres evaluar?</legend>
            {selected && (
              <div className="chosen">
                <Avatar id={selected.id} name={selected.name} />
                <span>{selected.name}<small>{splitSkills(selected.skills).slice(0, 4).join(", ")}</small></span>
              </div>
            )}
            <div className="find">
              <input
                className="input"
                type="search"
                value={filter}
                onChange={(e) => setFilter(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key !== "Enter") return;
                  e.preventDefault(); // Enter busca; no envía el formulario
                  search();
                }}
                placeholder={selected ? "Buscar a otra persona" : "Nombre, correo o habilidad"}
                aria-label="Buscar candidato"
              />
              <button type="button" className="btn" onClick={search} disabled={searching} aria-label="Buscar">
                <Icon name={searching ? "loader" : "search"} className={searching ? "spin" : ""} />
              </button>
            </div>
            {!selected && !found && <p className="muted">Escribe y pulsa Enter.</p>}
            {found && (
              <div aria-live="polite">
                <p className="muted">
                  {found.total === 0 && `Nadie coincide con "${found.q}".`}
                  {found.total > 1 && `${found.total} personas coinciden. Elige una.`}
                  {found.total > found.items.length && ` Se muestran ${found.items.length}: escribe el nombre completo para afinar.`}
                </p>
                <div className="picker">
                  {found.items.map((c) => (
                    <button key={c.id} type="button" onClick={() => choose(c)}>
                      <Avatar id={c.id} name={c.name} />
                      <span>{c.name}<small>{splitSkills(c.skills).slice(0, 4).join(", ")}</small></span>
                    </button>
                  ))}
                </div>
              </div>
            )}
          </fieldset>

          <BlindToggle checked={blind} onChange={setBlind} hint="La IA no recibe nombre, contacto, enlaces ni el PDF" />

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
              <Evaluation name={selected.name} score={result.score} text={result.evaluation} blind={result.blind} links={selected.links} />
            </article>
          )}
        </div>
      </div>
    </div>
  );
}

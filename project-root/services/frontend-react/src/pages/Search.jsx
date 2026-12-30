import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { semanticSearch } from "../api/searchApi";
import Icon from "../components/Icon";
import PageHeader from "../components/PageHeader";
import Person from "../components/Person";
import SearchBar from "../components/SearchBar";
import SkillChips from "../components/SkillChips";
import { errorMessage } from "../utils";

const examples = ["desarrollador python backend", "persona que maneje impuestos y finanzas", "diseñador con experiencia en Figma"];

export default function Search() {
  const [params, setParams] = useSearchParams();
  const query = params.get("q") || "";

  // key: al cambiar la consulta se reinicia el estado de la pantalla
  return <SearchView key={query} query={query} onSearch={(q) => setParams({ q })} />;
}

function SearchView({ query, onSearch }) {
  const [text, setText] = useState(query);
  const [results, setResults] = useState(null);
  const [error, setError] = useState("");
  const loading = Boolean(query) && !results && !error;

  useEffect(() => {
    if (!query) return undefined;
    let active = true;
    semanticSearch(query)
      .then((data) => active && setResults(data))
      .catch((err) => active && setError(errorMessage(err, "No fue posible buscar")));
    return () => {
      active = false;
    };
  }, [query]);

  return (
    <div>
      <PageHeader title="Buscar" description="Describe a la persona que necesitas. La búsqueda entiende el significado, así que no hace falta usar las palabras exactas del PDF." />

      <div className="search-panel">
        <SearchBar value={text} onChange={setText} onSubmit={onSearch} loading={loading} />
        <div className="chips">
          <span>Prueba con</span>
          {examples.map((example) => (
            <button key={example} type="button" className="chip" onClick={() => onSearch(example)} style={{ color: "var(--ink)" }}>
              {example}
            </button>
          ))}
        </div>
      </div>

      {error && <p className="notice section" role="alert">{error}</p>}

      {results?.length === 0 && (
        <div className="empty section">
          <h2>No hay candidatos para mostrar</h2>
          <p>Sube hojas de vida para poder buscar entre ellas.</p>
          <Link className="btn" to="/upload"><Icon name="upload" />Subir PDF</Link>
        </div>
      )}

      {results?.length > 0 && (
        <section className="section" aria-live="polite">
          <h2>Los más parecidos a "{query}"</h2>
          <p className="muted">La afinidad sirve para ordenar los resultados. No es una calificación de la persona.</p>
          <div className="results">
            {results.map((r, i) => {
              const affinity = Math.max(0, Math.round(r.score * 100));
              return (
                <article key={r.candidate_id} className={`card result ${i === 0 ? "first" : ""}`}>
                  <div>
                    <Person candidate={{ ...r, id: r.candidate_id }} />
                    <SkillChips skills={r.skills} />
                  </div>
                  <div>
                    <b>Afinidad {affinity}</b>
                    <div className="meter"><i style={{ width: `${affinity}%` }} /></div>
                  </div>
                  <Link className="btn small" to={`/insights?candidate=${r.candidate_id}`}><Icon name="spark" />Evaluar</Link>
                </article>
              );
            })}
          </div>
        </section>
      )}
    </div>
  );
}

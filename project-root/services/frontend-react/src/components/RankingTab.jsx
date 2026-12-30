import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { getRanking, moveCandidate } from "../api/vacanciesApi";
import { stageLabel } from "../stages";
import { errorMessage, experienceLabel } from "../utils";
import BulkEvaluate from "./BulkEvaluate";
import EvaluationModal from "./EvaluationModal";
import Icon from "./Icon";
import LinkList from "./LinkList";
import Pagination from "./Pagination";
import { Avatar } from "./Person";

export default function RankingTab({ vacancy, blind }) {
  const [page, setPage] = useState(1);
  const [sort, setSort] = useState("fit");
  const [data, setData] = useState(null);
  const [version, setVersion] = useState(0);
  const [evaluating, setEvaluating] = useState(null);
  const [error, setError] = useState("");
  const reload = () => setVersion((v) => v + 1);

  useEffect(() => {
    let active = true;
    getRanking(vacancy.id, { page, sort, blind })
      .then((res) => active && setData(res))
      .catch((err) => active && setError(errorMessage(err, "No fue posible ordenar a los candidatos")));
    return () => {
      active = false;
    };
  }, [vacancy.id, page, sort, blind, version]);

  const add = async (id) => {
    try {
      await moveCandidate(vacancy.id, id, "nuevo");
      reload();
    } catch (err) {
      setError(errorMessage(err, "No fue posible agregar a la persona"));
    }
  };

  if (error && !data) return <p className="notice" role="alert">{error}</p>;
  if (!data) return <p className="loading">Comparando a todos los candidatos...</p>;
  if (data.total === 0) {
    return (
      <div className="empty">
        <h2>No hay candidatos para comparar</h2>
        <p>Sube hojas de vida y aquí verás quién encaja mejor con esta vacante.</p>
        <Link className="btn" to="/upload"><Icon name="upload" />Subir PDF</Link>
      </div>
    );
  }

  return (
    <>
      {error && <p className="notice" role="alert">{error}</p>}
      <p className="muted lead">
        El encaje suma las habilidades que pide la vacante y lo parecido que es el perfil. Sirve para decidir a quién mirar primero.
        {!data.semantic && " Ahora mismo solo compara habilidades, porque el servicio de búsqueda no responde."}
      </p>
      <BulkEvaluate
        vacancyId={vacancy.id}
        total={data.total}
        blind={blind}
        onProgress={reload}
        onFinish={() => { setSort("score"); setPage(1); reload(); }}
      />
      <div className="toolbar">
        <label className="label" htmlFor="sort">Ordenar por</label>
        <select id="sort" className="input" value={sort} onChange={(e) => { setSort(e.target.value); setPage(1); }}>
          <option value="fit">Encaje</option>
          <option value="score">Puntaje de la IA</option>
        </select>
      </div>
      <div className="table-wrap">
        <table className="table ranking">
          <thead>
            <tr><th>Nombre</th><th>Encaje</th><th>Habilidades de la vacante</th><th>IA</th><th><span className="sr-only">Acciones</span></th></tr>
          </thead>
          <tbody>
            {data.items.map((p, i) => (
              <tr key={p.id}>
                <td>
                  <div className="person">
                    {blind ? <div className="avatar rank">{(data.page - 1) * 30 + i + 1}</div> : <Avatar id={p.id} name={p.name} />}
                    <div>
                      {blind ? <b>{p.name}</b> : <Link className="person-link" to={`/candidates/${p.id}`}>{p.name}</Link>}
                      <p className="muted">{experienceLabel(p.experience)}</p>
                      {p.has_projects && <p className="own">Con proyectos propios</p>}
                      <LinkList links={p.links} max={3} />
                    </div>
                  </div>
                </td>
                <td className="fit"><b>{p.fit}</b><div className="meter"><i style={{ width: `${p.fit}%` }} /></div></td>
                <td>
                  {p.matched.length + p.missing.length === 0 ? (
                    <span className="muted">La vacante no menciona habilidades conocidas</span>
                  ) : (
                    <>
                      <p>{p.matched.length} de {p.matched.length + p.missing.length}</p>
                      <ul className="chips">
                        {p.matched.map((s) => <li key={s} className="chip yes">{s}</li>)}
                        {p.missing.map((s) => <li key={s} className="chip no"><span className="sr-only">Le falta </span>{s}</li>)}
                      </ul>
                    </>
                  )}
                </td>
                <td>
                  <button className={`btn small ${p.score === null ? "ghost" : ""}`} onClick={() => setEvaluating(p)} aria-label={p.score === null ? `Evaluar a ${p.name}` : `Ver evaluación de ${p.name}`}>
                    <Icon name="spark" />{p.score ?? "Evaluar"}
                  </button>
                </td>
                <td>
                  <div className="actions end">
                    {p.stage ? (
                      <span className="badge ok">{stageLabel(p.stage)}</span>
                    ) : (
                      <button className="btn small" onClick={() => add(p.id)}><Icon name="plus" />Al proceso</button>
                    )}
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <Pagination page={data.page} pages={data.pages} onChange={(n) => { setPage(n); window.scrollTo({ top: 0 }); }} />
      {evaluating && (
        <EvaluationModal vacancyId={vacancy.id} person={evaluating} blind={blind} onClose={() => setEvaluating(null)} onEvaluated={reload} />
      )}
    </>
  );
}

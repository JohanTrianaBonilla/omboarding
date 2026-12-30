import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { exportUrl, getProcess, moveCandidate, removeFromProcess } from "../api/vacanciesApi";
import { STAGES } from "../stages";
import { errorMessage } from "../utils";
import EvaluationModal from "./EvaluationModal";
import Icon from "./Icon";
import MessageModal from "./MessageModal";

const FINALISTS = ["entrevista", "oferta", "contratado"];

export default function ProcessTab({ vacancy, blind, onSeeRanking }) {
  const [people, setPeople] = useState(null);
  const [version, setVersion] = useState(0);
  const [dragging, setDragging] = useState(null);
  const [over, setOver] = useState(null);
  const [writing, setWriting] = useState(null);
  const [evaluating, setEvaluating] = useState(null);
  const [scope, setScope] = useState("process");
  const [error, setError] = useState("");
  const reload = () => setVersion((v) => v + 1);

  useEffect(() => {
    let active = true;
    getProcess(vacancy.id, { blind })
      .then((res) => active && setPeople(res))
      .catch((err) => active && setError(errorMessage(err, "No fue posible cargar el proceso")));
    return () => {
      active = false;
    };
  }, [vacancy.id, blind, version]);

  const move = async (id, stage) => {
    if (people.find((p) => p.id === id)?.stage === stage) return;
    setPeople((current) => current.map((p) => (p.id === id ? { ...p, stage } : p)));
    setError("");
    try {
      await moveCandidate(vacancy.id, id, stage);
    } catch (err) {
      setError(errorMessage(err, "No fue posible mover a la persona"));
      reload();
    }
  };

  const remove = async (id) => {
    try {
      await removeFromProcess(vacancy.id, id);
      reload();
    } catch (err) {
      setError(errorMessage(err, "No fue posible sacar a la persona"));
    }
  };

  if (error && !people) return <p className="notice" role="alert">{error}</p>;
  if (!people) return <p className="loading">Cargando el proceso...</p>;
  if (people.length === 0) {
    return (
      <div className="empty">
        <h2>El proceso está vacío</h2>
        <p>En el ranking, pulsa "Al proceso" en las personas que te interesan. Aparecerán aquí para que las muevas por cada etapa.</p>
        <button className="btn" onClick={onSeeRanking}>Ver el ranking</button>
      </div>
    );
  }

  const exportable = scope === "process" ? people.length : people.filter((p) => FINALISTS.includes(p.stage)).length;

  return (
    <>
      {error && <p className="notice" role="alert">{error}</p>}
      <div className="toolbar">
        <p className="muted">Arrastra a cada persona o cambia su etapa en la tarjeta.</p>
        <div className="actions export">
          <select className="input" value={scope} onChange={(e) => setScope(e.target.value)} aria-label="Quiénes incluir en el informe">
            <option value="process">Todo el proceso</option>
            <option value="finalists">Solo finalistas</option>
          </select>
          {exportable > 0 ? (
            <>
              <a className="btn small" href={exportUrl(vacancy.id, "xlsx", { scope, blind })}><Icon name="download" />Excel</a>
              <a className="btn small" href={exportUrl(vacancy.id, "pdf", { scope, blind })}><Icon name="download" />PDF</a>
            </>
          ) : (
            <span className="muted">Nadie ha llegado a entrevista</span>
          )}
        </div>
      </div>

      <div className="board">
        {STAGES.map((stage) => {
          const inStage = people.filter((p) => p.stage === stage.id);
          return (
            <section
              key={stage.id}
              className={`column ${stage.id} ${over === stage.id ? "over" : ""}`}
              aria-label={stage.label}
              onDragOver={(e) => { e.preventDefault(); setOver(stage.id); }}
              onDragLeave={(e) => !e.currentTarget.contains(e.relatedTarget) && setOver(null)}
              onDrop={(e) => {
                e.preventDefault();
                setOver(null);
                if (dragging) move(dragging, stage.id);
              }}
            >
              <h3>{stage.label} <span>{inStage.length}</span></h3>
              {inStage.map((p) => (
                <article
                  key={p.id}
                  className={`ticket ${dragging === p.id ? "dragging" : ""}`}
                  draggable
                  onDragStart={(e) => {
                    e.dataTransfer.setData("text/plain", String(p.id));
                    e.dataTransfer.effectAllowed = "move";
                    setDragging(p.id);
                  }}
                  onDragEnd={() => { setDragging(null); setOver(null); }}
                >
                  {blind ? <b>{p.name}</b> : <Link className="person-link" to={`/candidates/${p.id}`} draggable={false}>{p.name}</Link>}
                  <p className="muted">Encaje {p.fit}{p.score !== null && ` · IA ${p.score}`}</p>
                  <select className="input" value={p.stage} onChange={(e) => move(p.id, e.target.value)} aria-label={`Etapa de ${p.name}`}>
                    {STAGES.map((s) => <option key={s.id} value={s.id}>{s.label}</option>)}
                  </select>
                  <div className="actions">
                    {(p.phone || p.email) && (
                      <button className="btn small" onClick={() => setWriting(p)} aria-label={`Escribir a ${p.name}`} title="Escribir mensaje"><Icon name="chat" /></button>
                    )}
                    <button className="btn ghost small" onClick={() => setEvaluating(p)} aria-label={`Evaluación de ${p.name}`} title="Evaluación con IA"><Icon name="spark" /></button>
                    <button className="btn ghost small" onClick={() => remove(p.id)} aria-label={`Sacar del proceso a ${p.name}`} title="Sacar del proceso"><Icon name="close" /></button>
                  </div>
                </article>
              ))}
            </section>
          );
        })}
      </div>

      {writing && (
        <MessageModal
          vacancyId={vacancy.id}
          person={writing}
          defaultPurpose={STAGES.find((s) => s.id === writing.stage).purpose}
          onClose={() => setWriting(null)}
          onSent={() => writing.stage === "nuevo" && move(writing.id, "contactado")}
        />
      )}
      {evaluating && (
        <EvaluationModal vacancyId={vacancy.id} person={evaluating} blind={blind} onClose={() => setEvaluating(null)} onEvaluated={reload} />
      )}
    </>
  );
}

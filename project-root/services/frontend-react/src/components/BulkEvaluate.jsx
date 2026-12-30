import { useEffect, useRef, useState } from "react";
import { evaluateCandidate, getRanking } from "../api/vacanciesApi";
import { errorMessage } from "../utils";
import AiSetup from "./AiSetup";
import Icon from "./Icon";

const AT_ONCE = 2; // el plan gratuito de Gemini limita las peticiones por minuto
const MAX_FAILURES = 3;

async function bestCandidates(vacancyId, amount, blind) {
  const people = [];
  let page = 1;
  let pages = 1;
  while (page <= pages && people.length < amount) {
    const res = await getRanking(vacancyId, { page, page_size: 100, blind });
    people.push(...res.items);
    pages = res.pages;
    page += 1;
  }
  return people.slice(0, amount);
}

/** Evalúa con IA a los que mejor encajan. Cada resultado se guarda al instante, así que se puede parar y seguir. */
export default function BulkEvaluate({ vacancyId, total, blind, onProgress, onFinish }) {
  const [amount, setAmount] = useState("10");
  const [repeat, setRepeat] = useState(false);
  const [run, setRun] = useState(null);
  const [message, setMessage] = useState("");
  const [needsKey, setNeedsKey] = useState(false);
  const stopped = useRef(false);

  useEffect(() => {
    stopped.current = false;
    return () => {
      stopped.current = true;
    };
  }, []);

  const start = async () => {
    stopped.current = false;
    setMessage("");
    setNeedsKey(false);
    setRun({ done: 0, total: 0 });
    let done = 0;
    let failures = 0;
    let problem = "";
    try {
      const people = await bestCandidates(vacancyId, amount === "all" ? Infinity : Number(amount), blind);
      const queue = people.filter((p) => repeat || !p.evaluation);
      const count = queue.length;
      if (count === 0) {
        setMessage("Todas estas personas ya estaban evaluadas.");
        setRun(null);
        onFinish();
        return;
      }
      setRun({ done, total: count });

      const worker = async () => {
        while (queue.length && !stopped.current) {
          const person = queue.shift();
          try {
            await evaluateCandidate(vacancyId, person.id, blind);
            done += 1;
            setRun({ done, total: count });
            onProgress();
          } catch (err) {
            failures += 1;
            problem = errorMessage(err, "No fue posible evaluar a una persona");
            const status = err.response?.status;
            if (status === 503) setNeedsKey(true);
            // Sin cupo o sin clave fallarían todas: es mejor parar
            if (status === 429 || status === 503 || failures >= MAX_FAILURES) stopped.current = true;
          }
        }
      };
      await Promise.all(Array.from({ length: AT_ONCE }, worker));

      const missing = count - done;
      setMessage(
        `${done} ${done === 1 ? "persona evaluada" : "personas evaluadas"}.` +
          (missing > 0 ? ` Faltaron ${missing}. ${problem} Lo hecho quedó guardado: vuelve a pulsar para seguir.` : "")
      );
    } catch (err) {
      setMessage(errorMessage(err, "No fue posible cargar a los candidatos"));
    }
    setRun(null);
    onFinish();
  };

  return (
    <div className="card bulk">
      <div className="actions">
        <label className="label" htmlFor="amount">Evaluar con IA a</label>
        <select id="amount" className="input" value={amount} onChange={(e) => setAmount(e.target.value)} disabled={!!run}>
          <option value="10">los 10 que mejor encajan</option>
          {total > 10 && <option value="20">los 20 que mejor encajan</option>}
          {total > 20 && <option value="50">los 50 que mejor encajan</option>}
          <option value="all">todos ({total})</option>
        </select>
        {run ? (
          <button className="btn ghost" onClick={() => { stopped.current = true; }}>Parar</button>
        ) : (
          <button className="btn" onClick={start}><Icon name="spark" />Evaluar de una vez</button>
        )}
        <label className="check">
          <input type="checkbox" checked={repeat} onChange={(e) => setRepeat(e.target.checked)} disabled={!!run} />
          Repetir las ya evaluadas
        </label>
      </div>
      {run && (
        <div className="progress">
          <p>
            <b>{run.total ? `${run.done} de ${run.total} evaluadas` : "Preparando la lista..."}</b>
            <span>No cierres esta pestaña. Lo evaluado se va guardando.</span>
          </p>
          <div className="meter"><i style={{ width: `${run.total ? (run.done / run.total) * 100 : 0}%` }} /></div>
        </div>
      )}
      {message && <p role="status">{message}</p>}
      {needsKey && <AiSetup />}
    </div>
  );
}

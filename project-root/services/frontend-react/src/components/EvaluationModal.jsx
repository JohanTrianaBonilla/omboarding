import { useState } from "react";
import { evaluateCandidate } from "../api/vacanciesApi";
import { errorMessage } from "../utils";
import AiSetup from "./AiSetup";
import Evaluation from "./Evaluation";
import Icon from "./Icon";
import Modal from "./Modal";

/** Muestra la evaluación guardada o pide una nueva. */
export default function EvaluationModal({ vacancyId, person, blind, onClose, onEvaluated }) {
  const [result, setResult] = useState(
    person.evaluation ? { score: person.score, evaluation: person.evaluation, blind: person.evaluated_blind } : null
  );
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const run = async () => {
    setLoading(true);
    setError("");
    try {
      setResult(await evaluateCandidate(vacancyId, person.id, blind));
      onEvaluated();
    } catch (err) {
      setError(errorMessage(err, "No fue posible generar la evaluación"));
    }
    setLoading(false);
  };

  return (
    <Modal title="Evaluación con IA" onClose={onClose}>
      <div className="stack">
        {!result && <AiSetup />}
        {!result && (
          <p>
            La IA va a comparar a <b>{person.name}</b> con esta vacante.{" "}
            {blind ? "Solo recibe sus habilidades, años de experiencia y proyectos, sin el nombre." : "Recibe el texto de su hoja de vida, sin teléfono, correo ni enlaces."}
          </p>
        )}
        {error && <p className="notice" role="alert">{error}</p>}
        {result && <Evaluation name={person.name} score={result.score} text={result.evaluation} blind={result.blind} links={person.links} />}
        <div className="actions">
          <button className={`btn ${result ? "ghost" : ""}`} onClick={run} disabled={loading}>
            <Icon name={loading ? "loader" : "spark"} className={loading ? "spin" : ""} />
            {loading ? "Analizando el perfil..." : result ? "Volver a evaluar" : "Evaluar"}
          </button>
        </div>
      </div>
    </Modal>
  );
}

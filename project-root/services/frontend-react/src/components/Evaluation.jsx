import Markdown from "react-markdown";
import LinkList from "./LinkList";

export default function Evaluation({ name, score, text, blind, links }) {
  return (
    <div>
      <div className="score">
        {score !== null && <strong>{score}</strong>}
        <div>
          <h3>{name}</h3>
          <p>{score !== null ? "de 100 para esta vacante" : "La IA no dio un puntaje"}{blind && ". Evaluación a ciegas"}</p>
          {score !== null && <div className="meter"><i style={{ width: `${score}%` }} /></div>}
        </div>
      </div>
      {!blind && links && (
        <div className="eval-links">
          <LinkList links={links} />
          <p className="muted">La IA no abre estos enlaces. Míralos tú antes de decidir.</p>
        </div>
      )}
      <div className="prose"><Markdown>{text}</Markdown></div>
    </div>
  );
}

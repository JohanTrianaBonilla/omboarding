import { useState } from "react";
import { draftMessage } from "../api/vacanciesApi";
import { errorMessage, whatsappUrl } from "../utils";
import Icon from "./Icon";
import Modal from "./Modal";

const PURPOSES = {
  invitar: "Invitar al proceso",
  entrevista: "Proponer una entrevista",
  oferta: "Presentar una oferta",
  descartar: "Agradecer y cerrar",
};

export default function MessageModal({ vacancyId, person, defaultPurpose, onClose, onSent }) {
  const [channel, setChannel] = useState(person.phone ? "whatsapp" : "email");
  const [purpose, setPurpose] = useState(defaultPurpose);
  const [draft, setDraft] = useState(null);
  const [loading, setLoading] = useState(false);
  const [copied, setCopied] = useState(false);
  const [error, setError] = useState("");

  const write = async () => {
    setLoading(true);
    setError("");
    try {
      setDraft({ ...(await draftMessage(vacancyId, person.id, { channel, purpose })), channel });
    } catch (err) {
      setError(errorMessage(err, "No fue posible redactar el mensaje"));
    }
    setLoading(false);
  };

  const copy = async () => {
    await navigator.clipboard.writeText(draft.text);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  const link = draft && (draft.channel === "whatsapp"
    ? `${whatsappUrl(person.phone)}?text=${encodeURIComponent(draft.text)}`
    : `mailto:${person.email}?subject=${encodeURIComponent(draft.subject)}&body=${encodeURIComponent(draft.text)}`);

  return (
    <Modal title={`Mensaje para ${person.name}`} onClose={onClose}>
      <div className="stack">
        <div className="two">
          <label className="field">
            <span>Enviar por</span>
            <select className="input" value={channel} onChange={(e) => { setChannel(e.target.value); setDraft(null); }}>
              {person.phone && <option value="whatsapp">WhatsApp</option>}
              {person.email && <option value="email">Correo</option>}
            </select>
          </label>
          <label className="field">
            <span>Para</span>
            <select className="input" value={purpose} onChange={(e) => setPurpose(e.target.value)}>
              {Object.entries(PURPOSES).map(([id, label]) => <option key={id} value={id}>{label}</option>)}
            </select>
          </label>
        </div>

        <button className={`btn ${draft ? "ghost" : ""}`} onClick={write} disabled={loading}>
          <Icon name={loading ? "loader" : "spark"} className={loading ? "spin" : ""} />
          {loading ? "Escribiendo..." : draft ? "Escribir otra versión" : "Escribir mensaje"}
        </button>
        {error && <p className="notice" role="alert">{error}</p>}

        {draft && (
          <>
            {!draft.ai && <p className="muted">Es una plantilla fija. Con una clave de Gemini, la IA lo adapta a cada persona.</p>}
            {draft.channel === "email" && (
              <label className="field">
                <span>Asunto</span>
                <input className="input" value={draft.subject} onChange={(e) => setDraft({ ...draft, subject: e.target.value })} />
              </label>
            )}
            <label className="field">
              <span>Mensaje</span>
              <textarea className="input" rows={9} value={draft.text} onChange={(e) => setDraft({ ...draft, text: e.target.value })} />
              <small>Revísalo y completa lo que esté entre [corchetes] antes de enviarlo.</small>
            </label>
            <div className="actions">
              <a className="btn" href={link} target="_blank" rel="noreferrer" onClick={onSent}>
                <Icon name={draft.channel === "whatsapp" ? "chat" : "mail"} />
                {draft.channel === "whatsapp" ? "Abrir en WhatsApp" : "Abrir en el correo"}
              </a>
              <button className="btn ghost" onClick={copy}><Icon name="copy" />{copied ? "Copiado" : "Copiar"}</button>
            </div>
          </>
        )}
      </div>
    </Modal>
  );
}

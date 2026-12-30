import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { deleteCandidate, getCandidateById } from "../api/candidatesApi";
import Icon from "../components/Icon";
import LinkList from "../components/LinkList";
import { Avatar } from "../components/Person";
import SkillChips from "../components/SkillChips";
import { errorMessage, experienceLabel, telUrl, whatsappUrl } from "../utils";

function CopyButton({ value, label }) {
  const [copied, setCopied] = useState(false);

  const copy = async () => {
    await navigator.clipboard.writeText(value);
    setCopied(true);
    setTimeout(() => setCopied(false), 1500);
  };

  return (
    <button className="btn ghost small" onClick={copy} aria-label={`Copiar ${label}`}>
      <Icon name="copy" />{copied ? "Copiado" : "Copiar"}
    </button>
  );
}

export default function CandidateDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [candidate, setCandidate] = useState(null);
  const [confirming, setConfirming] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    getCandidateById(id)
      .then((res) => setCandidate(res.data))
      .catch((err) =>
        setError(err.response?.status === 404 ? "Este candidato ya no existe." : errorMessage(err, "No fue posible cargar el candidato"))
      );
  }, [id]);

  const handleDelete = async () => {
    try {
      await deleteCandidate(id);
      navigate("/candidates");
    } catch (err) {
      setError(errorMessage(err, "No fue posible eliminar el candidato"));
    }
  };

  return (
    <div>
      <Link className="back" to="/candidates"><Icon name="back" />Todos los candidatos</Link>
      {error && <p className="notice" role="alert">{error}</p>}
      {!candidate && !error && <p className="loading">Cargando...</p>}

      {candidate && (
        <>
          <header className="profile">
            <Avatar id={candidate.id} name={candidate.name} />
            <div>
              <h1>{candidate.name}</h1>
              <p>{experienceLabel(candidate.experience)}</p>
            </div>
            <Link className="btn lime" to={`/insights?candidate=${candidate.id}`}><Icon name="spark" />Evaluar con IA</Link>
          </header>

          <div className="profile-grid">
            <section className="card contact">
              <h2>Contacto</h2>

              {candidate.phone && (
                <div>
                  <p className="contact-value">{candidate.phone}</p>
                  <div className="actions">
                    <a className="btn small" href={whatsappUrl(candidate.phone)} target="_blank" rel="noreferrer"><Icon name="chat" />WhatsApp</a>
                    <a className="btn ghost small" href={telUrl(candidate.phone)}><Icon name="phone" />Llamar</a>
                    <CopyButton value={candidate.phone} label="teléfono" />
                  </div>
                </div>
              )}

              {candidate.email && (
                <div>
                  <p className="contact-value">{candidate.email}</p>
                  <div className="actions">
                    <a className="btn small" href={`mailto:${candidate.email}`}><Icon name="mail" />Escribir correo</a>
                    <CopyButton value={candidate.email} label="correo" />
                  </div>
                </div>
              )}

              {(!candidate.phone || !candidate.email) && (
                <p className="muted">
                  Falta {[!candidate.phone && "el teléfono", !candidate.email && "el correo"].filter(Boolean).join(" y ")}.{" "}
                  <Link to={`/edit/${candidate.id}`}>Agregar</Link>
                </p>
              )}
            </section>

            <section className="card">
              <h2>Habilidades</h2>
              <SkillChips skills={candidate.skills} max={100} />
              {candidate.links && (
                <>
                  <h2 className="spaced">Enlaces</h2>
                  <LinkList links={candidate.links} />
                </>
              )}
            </section>
            {candidate.projects && (
              <section className="card wide">
                <h2>Proyectos propios</h2>
                <p className="pre">{candidate.projects}</p>
              </section>
            )}
          </div>

          <div className="actions">
            <Link className="btn ghost" to={`/edit/${candidate.id}`}><Icon name="edit" />Editar datos</Link>
            {confirming ? (
              <>
                <button className="btn danger" onClick={handleDelete}>Sí, eliminar</button>
                <button className="btn ghost" onClick={() => setConfirming(false)}>Cancelar</button>
              </>
            ) : (
              <button className="btn ghost" onClick={() => setConfirming(true)}><Icon name="trash" />Eliminar</button>
            )}
          </div>
        </>
      )}
    </div>
  );
}

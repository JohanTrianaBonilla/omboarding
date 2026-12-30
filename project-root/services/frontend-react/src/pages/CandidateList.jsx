import { useEffect, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { deleteCandidate, getCandidatePage } from "../api/candidatesApi";
import Icon from "../components/Icon";
import PageHeader from "../components/PageHeader";
import Pagination from "../components/Pagination";
import { Avatar } from "../components/Person";
import SkillChips from "../components/SkillChips";
import { errorMessage, experienceLabel, telUrl, whatsappUrl } from "../utils";

const PAGE_SIZE = 30;

export default function CandidateList() {
  // La página, el filtro y el orden viven en la URL: "atrás" y recargar los conservan
  const [params, setParams] = useSearchParams();
  const page = Number(params.get("page")) || 1;
  const q = params.get("q") || "";
  const sort = params.get("sort") || "recent";

  const [text, setText] = useState(q);
  const [data, setData] = useState(null);
  const [version, setVersion] = useState(0);
  const [confirmId, setConfirmId] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    getCandidatePage({ page, q, sort, page_size: PAGE_SIZE })
      .then((res) => {
        if (!active) return;
        setData(res.data);
        setError("");
      })
      .catch((err) => active && setError(errorMessage(err, "No fue posible cargar los candidatos")));
    return () => {
      active = false;
    };
  }, [page, q, sort, version]);

  const update = (changes) => {
    const next = { q, sort, page: 1, ...changes };
    setParams(Object.fromEntries(Object.entries(next).filter(([, value]) => value && value !== 1 && value !== "recent")));
  };

  // Espera a que se deje de escribir para no consultar en cada tecla
  useEffect(() => {
    const value = text.trim();
    if (value === q) return undefined;
    const timer = setTimeout(() => {
      setParams((current) => {
        const next = new URLSearchParams(current);
        next.delete("page");
        if (value) next.set("q", value);
        else next.delete("q");
        return next;
      }, { replace: true });
    }, 300);
    return () => clearTimeout(timer);
  }, [text, q, setParams]);

  const changePage = (n) => {
    update({ page: n });
    window.scrollTo({ top: 0 });
  };

  const handleDelete = async (id) => {
    try {
      await deleteCandidate(id);
      setVersion((v) => v + 1);
    } catch (err) {
      setError(errorMessage(err, "No fue posible eliminar el candidato"));
    }
    setConfirmId(null);
  };

  const first = data ? (data.page - 1) * PAGE_SIZE + 1 : 0;

  return (
    <div>
      <PageHeader title="Candidatos" description="Todas las personas registradas. Haz clic en un nombre para ver su ficha y contactarla.">
        <div className="actions">
          <Link className="btn ghost" to="/create"><Icon name="plus" />Crear a mano</Link>
          <Link className="btn" to="/upload"><Icon name="upload" />Subir PDF</Link>
        </div>
      </PageHeader>

      {error && <p className="notice" role="alert">{error}</p>}
      {!data && !error && <p className="loading">Cargando candidatos...</p>}

      {data?.total === 0 && !q && (
        <div className="empty">
          <h2>Todavía no hay candidatos</h2>
          <p>Sube una hoja de vida en PDF y aparecerá aquí con sus habilidades y datos de contacto.</p>
          <Link className="btn" to="/upload"><Icon name="upload" />Subir la primera</Link>
        </div>
      )}

      {data && (data.total > 0 || q) && (
        <>
          <div className="toolbar">
            <input
              className="input"
              type="search"
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder="Nombre, habilidad, correo o teléfono"
              aria-label="Filtrar candidatos"
            />
            <select className="input" value={sort} onChange={(e) => update({ sort: e.target.value })} aria-label="Ordenar">
              <option value="recent">Más recientes</option>
              <option value="name">Nombre (A-Z)</option>
              <option value="experience">Más experiencia</option>
            </select>
            <p className="muted" aria-live="polite">
              {data.total === 0 ? `Nadie coincide con "${q}"` : `${first} a ${first + data.items.length - 1} de ${data.total}`}
            </p>
          </div>

          {data.total > 0 && (
            <div className="table-wrap">
              <table className="table">
                <thead>
                  <tr>
                    <th>Nombre</th>
                    <th>Contacto</th>
                    <th>Experiencia</th>
                    <th>Habilidades</th>
                    <th><span className="sr-only">Acciones</span></th>
                  </tr>
                </thead>
                <tbody>
                  {data.items.map((c) => (
                    <tr key={c.id}>
                      <td>
                        <div className="person">
                          <Avatar id={c.id} name={c.name} />
                          <Link className="person-link" to={`/candidates/${c.id}`}>{c.name}</Link>
                        </div>
                      </td>
                      <td>
                        <div className="contact-cell">
                          {c.email && <a href={`mailto:${c.email}`}>{c.email}</a>}
                          {c.phone && (
                            <span>
                              <a href={telUrl(c.phone)}>{c.phone}</a>
                              <a className="wa" href={whatsappUrl(c.phone)} target="_blank" rel="noreferrer" aria-label={`Escribir por WhatsApp a ${c.name}`} title="WhatsApp">
                                <Icon name="chat" />
                              </a>
                            </span>
                          )}
                          {!c.email && !c.phone && <Link className="muted" to={`/edit/${c.id}`}>Agregar contacto</Link>}
                        </div>
                      </td>
                      <td className="exp">{c.experience ? experienceLabel(c.experience).replace(" de experiencia", "") : <span className="muted">Sin dato</span>}</td>
                      <td><SkillChips skills={c.skills} max={3} /></td>
                      <td>
                        {confirmId === c.id ? (
                          <div className="actions end">
                            <button className="btn danger small" onClick={() => handleDelete(c.id)}>Sí, eliminar</button>
                            <button className="btn ghost small" onClick={() => setConfirmId(null)}>Cancelar</button>
                          </div>
                        ) : (
                          <div className="actions end">
                            <Link className="btn small" to={`/insights?candidate=${c.id}`} aria-label={`Evaluar a ${c.name}`} title="Evaluar con IA"><Icon name="spark" /></Link>
                            <Link className="btn ghost small" to={`/edit/${c.id}`} aria-label={`Editar a ${c.name}`} title="Editar"><Icon name="edit" /></Link>
                            <button className="btn ghost small" onClick={() => setConfirmId(c.id)} aria-label={`Eliminar a ${c.name}`} title="Eliminar"><Icon name="trash" /></button>
                          </div>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
          <Pagination page={data.page} pages={data.pages} onChange={changePage} />
        </>
      )}
    </div>
  );
}

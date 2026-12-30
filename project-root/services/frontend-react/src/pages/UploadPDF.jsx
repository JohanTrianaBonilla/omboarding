import { useState } from "react";
import { Link } from "react-router-dom";
import axios from "../api/axiosClient";
import { getCandidateById } from "../api/candidatesApi";
import Icon from "../components/Icon";
import PageHeader from "../components/PageHeader";
import Person from "../components/Person";
import SkillChips from "../components/SkillChips";
import { errorMessage } from "../utils";

const EXAMPLES = ["cv-desarrolladora.pdf", "cv-contador.pdf"];
const BADGES = {
  waiting: ["", "En espera"],
  reading: ["", "Leyendo..."],
  ok: ["ok", "Candidato creado"],
  dup: ["dup", "Ya estaba cargado"],
  error: ["error", "No se pudo cargar"],
};

export default function UploadPDF() {
  const [rows, setRows] = useState([]);
  const [busy, setBusy] = useState(false);
  const [over, setOver] = useState(false);

  const count = (status) => rows.filter((row) => row.status === status).length;
  const [created, repeated, failed] = [count("ok"), count("dup"), count("error")];
  const done = created + repeated + failed;

  const patch = (key, changes) =>
    setRows((current) => current.map((row) => (row.key === key ? { ...row, ...changes } : row)));

  const uploadAll = async (fileList) => {
    const batch = Array.from(fileList).map((file) => ({ key: crypto.randomUUID(), file, status: "waiting" }));
    if (!batch.length || busy) return;

    setBusy(true);
    setRows((current) => [...batch, ...current]);

    for (const { key, file } of batch) {
      patch(key, { status: "reading" });
      const formData = new FormData();
      formData.append("file", file);
      try {
        const res = await axios.post("/files/upload-pdf", formData, {
          headers: { "Content-Type": "multipart/form-data" },
        });
        const candidate = (await getCandidateById(res.data.candidate_id)).data;
        patch(key, { status: res.data.duplicate ? "dup" : "ok", candidate });
      } catch (err) {
        patch(key, { status: "error", message: errorMessage(err, "Error subiendo el PDF") });
      }
    }
    setBusy(false);
  };

  const uploadExamples = async () => {
    const files = await Promise.all(
      EXAMPLES.map(async (name) => {
        const res = await fetch(`/ejemplos/${name}`);
        return new File([await res.blob()], name, { type: "application/pdf" });
      })
    );
    uploadAll(files);
  };

  return (
    <div>
      <PageHeader title="Subir hojas de vida" description="Cada PDF se convierte en un candidato con su nombre, contacto, habilidades y años de experiencia. Si ya lo habías subido, no se repite." />

      <label
        className={`drop ${over ? "over" : ""}`}
        onDragOver={(e) => { e.preventDefault(); setOver(true); }}
        onDragLeave={() => setOver(false)}
        onDrop={(e) => { e.preventDefault(); setOver(false); uploadAll(e.dataTransfer.files); }}
      >
        <input
          type="file"
          accept="application/pdf"
          multiple
          disabled={busy}
          onChange={(e) => { uploadAll(e.target.files); e.target.value = ""; }}
        />
        <Icon name={busy ? "loader" : "upload"} className={busy ? "spin" : ""} />
        <h2>{busy ? "Leyendo los PDFs..." : "Arrastra aquí tus PDFs"}</h2>
        <p>o haz clic para elegirlos. Puedes subir varios a la vez.</p>
      </label>
      <div className="actions">
        <span className="muted">¿No tienes uno a la mano?</span>
        <button className="btn ghost small" onClick={uploadExamples} disabled={busy}>Usar 2 hojas de vida de ejemplo</button>
      </div>

      {rows.length > 0 && (
        <section className="section">
          <div className="section-head">
            <h2>Resultado</h2>
            <Link className="btn ghost small" to="/candidates">Ver candidatos</Link>
          </div>
          <div className="card progress">
            <p>
              <b>{done} de {rows.length} PDFs</b>
              <span>{created} nuevos</span>
              {repeated > 0 && <span>{repeated} ya estaban</span>}
              {failed > 0 && <span>{failed} con error</span>}
            </p>
            <div className="meter"><i style={{ width: `${(done / rows.length) * 100}%` }} /></div>
          </div>
          <div className="results">
            {rows.map((row) => (
              <article key={row.key} className="card upload-row">
                <div className="upload-top">
                  <span>{row.file.name}</span>
                  <span className={`badge ${BADGES[row.status][0]}`}>{BADGES[row.status][1]}</span>
                </div>
                {row.message && <p className="muted">{row.message}</p>}
                {row.candidate && (
                  <>
                    <Person candidate={row.candidate} />
                    <p className="muted">
                      {[row.candidate.phone, row.candidate.email].filter(Boolean).join(" · ") || "No encontré teléfono ni correo en este PDF"}
                    </p>
                    <SkillChips skills={row.candidate.skills} max={14} />
                    <div className="actions">
                      <Link className="btn ghost small" to={`/edit/${row.candidate.id}`}><Icon name="edit" />Corregir datos</Link>
                    </div>
                  </>
                )}
              </article>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}

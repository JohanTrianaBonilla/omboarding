import { useEffect, useState } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router-dom";
import { getVacancy, readDocument, saveVacancy } from "../api/vacanciesApi";
import Icon from "../components/Icon";
import PageHeader from "../components/PageHeader";
import { errorMessage } from "../utils";
import { TEMPLATES } from "../vacancyTemplates";

export default function VacancyForm() {
  const { id } = useParams();
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const [form, setForm] = useState(id ? null : { title: "", description: "" });
  const [reading, setReading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!id) return;
    getVacancy(id)
      .then(({ title, description }) => setForm({ title, description }))
      .catch((err) => setError(errorMessage(err, "No fue posible cargar la vacante")));
  }, [id]);

  const load = async (e) => {
    const file = e.target.files[0];
    e.target.value = "";
    if (!file) return;
    setReading(true);
    setError("");
    try {
      const { text } = await readDocument(file);
      setForm((current) => ({
        title: current.title || file.name.replace(/\.[^.]+$/, "").replace(/[-_]+/g, " ").slice(0, 120),
        description: text,
      }));
    } catch (err) {
      setError(errorMessage(err, "No fue posible leer el documento"));
    }
    setReading(false);
  };

  const submit = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      const saved = await saveVacancy(id, form);
      // Si se creó desde "Evaluar con IA", vuelve allí con la vacante elegida
      if (params.get("back") === "insights") {
        const candidate = params.get("candidate");
        navigate(`/insights?vacancy=${saved.id}${candidate ? `&candidate=${candidate}` : ""}`);
      } else {
        navigate(`/vacancies/${saved.id}`);
      }
    } catch (err) {
      setError(errorMessage(err, "Revisa el título y la descripción"));
      setSaving(false);
    }
  };

  return (
    <div>
      <PageHeader
        title={id ? "Editar vacante" : "Nueva vacante"}
        description="Cuenta qué hace la persona, qué debe saber y qué sumaría puntos. Mientras más claras las habilidades, mejor el ranking."
      />
      {error && <p className="notice" role="alert" style={{ marginBottom: 16 }}>{error}</p>}
      {form && (
        <form className="card form-card" onSubmit={submit}>
          {!id && (
            <div className="field">
              <span>Empieza con una plantilla</span>
              <div className="chips">
                {TEMPLATES.map((t) => (
                  <button key={t.title} type="button" className="chip" onClick={() => setForm(t)}>{t.title}</button>
                ))}
              </div>
            </div>
          )}
          <label className="field">
            <span>Título del cargo</span>
            <input className="input" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} maxLength={120} placeholder="Desarrollador backend" required />
          </label>
          <div className="field">
            <div className="section-head" style={{ margin: 0 }}>
              <label className="label" htmlFor="description">Lo que buscas</label>
              <label className="btn ghost small file">
                <input type="file" accept=".pdf,.docx,.txt" onChange={load} disabled={reading} />
                <Icon name={reading ? "loader" : "upload"} className={reading ? "spin" : ""} />
                {reading ? "Leyendo..." : "Cargar Word o PDF"}
              </label>
            </div>
            <textarea id="description" className="input" rows={14} value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} maxLength={20000} required />
          </div>
          <div className="actions">
            <button className="btn" type="submit" disabled={saving}>{saving ? "Guardando..." : "Guardar vacante"}</button>
            <Link className="btn ghost" to={id ? `/vacancies/${id}` : "/vacancies"}>Cancelar</Link>
          </div>
        </form>
      )}
    </div>
  );
}

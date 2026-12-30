import { Link } from "react-router-dom";
import SkillChips from "./SkillChips";

export default function CandidateForm({ formData, setFormData, onSubmit, saving, error }) {
  const update = (field) => (e) => setFormData({ ...formData, [field]: e.target.value });

  return (
    <form className="card form-card" onSubmit={onSubmit}>
      <label className="field">
        <span>Nombre completo</span>
        <input className="input" value={formData.name} onChange={update("name")} maxLength={100} required />
      </label>

      <div className="two">
        <label className="field">
          <span>Teléfono</span>
          <input className="input" type="tel" value={formData.phone || ""} onChange={update("phone")} maxLength={40} placeholder="300 123 4567" />
        </label>
        <label className="field">
          <span>Correo</span>
          <input className="input" type="email" value={formData.email || ""} onChange={update("email")} maxLength={254} placeholder="nombre@correo.com" />
        </label>
      </div>

      <label className="field">
        <span>Habilidades</span>
        <input
          className="input"
          value={formData.skills || ""}
          onChange={update("skills")}
          placeholder="Python, Excel, Inglés"
        />
        <small>Sepáralas con comas.</small>
      </label>
      {formData.skills && <SkillChips skills={formData.skills} max={40} />}

      <label className="field">
        <span>Años de experiencia laboral</span>
        <input className="input" value={formData.experience || ""} onChange={update("experience")} placeholder="5" />
        <small>Solo empleo. Si no ha trabajado, escribe "Sin experiencia laboral" y cuenta sus proyectos abajo.</small>
      </label>

      <label className="field">
        <span>Proyectos propios</span>
        <textarea className="input" rows={5} value={formData.projects || ""} onChange={update("projects")} maxLength={5000} placeholder="Talento: plataforma para gestionar candidatos, con FastAPI y React" />
        <small>Lo que ha creado por su cuenta o estudiando. La IA lo valora aparte del empleo.</small>
      </label>

      <label className="field">
        <span>Enlaces</span>
        <textarea className="input" rows={3} value={formData.links || ""} onChange={update("links")} maxLength={4000} placeholder={"https://github.com/usuario\nhttps://miportafolio.com"} />
        <small>LinkedIn, GitHub o portafolio. Uno por línea.</small>
      </label>

      {error && <p className="notice" role="alert">{error}</p>}

      <div className="actions">
        <button className="btn" type="submit" disabled={saving}>
          {saving ? "Guardando..." : "Guardar candidato"}
        </button>
        <Link className="btn ghost" to="/candidates">Cancelar</Link>
      </div>
    </form>
  );
}

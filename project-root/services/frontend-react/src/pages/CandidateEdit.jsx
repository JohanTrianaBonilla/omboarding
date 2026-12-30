import { useState, useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import { getCandidateById, updateCandidate } from "../api/candidatesApi";
import CandidateForm from "../components/CandidateForm";
import PageHeader from "../components/PageHeader";
import { errorMessage } from "../utils";

export default function CandidateEdit() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [formData, setFormData] = useState(null);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    getCandidateById(id)
      .then((res) => setFormData(res.data))
      .catch((err) => setError(errorMessage(err, "No fue posible cargar el candidato")));
  }, [id]);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      await updateCandidate(id, formData);
      navigate("/candidates");
    } catch (err) {
      setError(errorMessage(err, "Revisa los datos: los enlaces deben ser direcciones web"));
      setSaving(false);
    }
  };

  return (
    <div>
      <PageHeader title="Editar candidato" description="Corrige lo que el PDF no trajo bien. La búsqueda se actualiza al guardar." />
      {formData && <CandidateForm {...{ formData, setFormData, saving, error }} onSubmit={handleSubmit} />}
      {!formData && error && <p className="notice" role="alert">{error}</p>}
    </div>
  );
}

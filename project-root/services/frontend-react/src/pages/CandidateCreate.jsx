import { useState } from "react";
import { useNavigate } from "react-router-dom";
import CandidateForm from "../components/CandidateForm";
import PageHeader from "../components/PageHeader";
import { createCandidate } from "../api/candidatesApi";
import { errorMessage } from "../utils";

export default function CandidateCreate() {
  const navigate = useNavigate();
  const [formData, setFormData] = useState({ name: "", phone: "", email: "", skills: "", experience: "", projects: "", links: "" });
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setSaving(true);
    try {
      await createCandidate(formData);
      navigate("/candidates");
    } catch (err) {
      setError(errorMessage(err, "Revisa los datos: los enlaces deben ser direcciones web"));
      setSaving(false);
    }
  };

  return (
    <div>
      <PageHeader title="Nuevo candidato" description="Para registrar a alguien sin hoja de vida. Si tienes el PDF, es más rápido subirlo." />
      <CandidateForm {...{ formData, setFormData, saving, error }} onSubmit={handleSubmit} />
    </div>
  );
}

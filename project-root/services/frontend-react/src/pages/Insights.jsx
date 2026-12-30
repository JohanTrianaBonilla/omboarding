import { useEffect, useState } from "react";
import { getCandidates } from "../api/candidatesApi";
import { generateInsight } from "../api/insightsApi";

export default function Insights() {
  const [candidates, setCandidates] = useState([]);
  const [candidateId, setCandidateId] = useState("");
  const [jobDescription, setJobDescription] = useState("");
  const [insight, setInsight] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    getCandidates()
      .then((res) => setCandidates(res.data))
      .catch(() => setError("No fue posible cargar los candidatos"));
  }, []);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    setInsight("");

    try {
      setInsight(await generateInsight(Number(candidateId), jobDescription));
    } catch (err) {
      const detail = err.response?.data?.detail;
      setError(typeof detail === "string" ? detail : "Error generando el insight");
    } finally {
      setLoading(false);
    }
  };

  return (
    <section style={styles.page}>
      <h2>Evaluar candidato para una vacante</h2>

      <form onSubmit={handleSubmit} style={styles.form}>
        <label htmlFor="candidate">Candidato</label>
        <select
          id="candidate"
          value={candidateId}
          onChange={(e) => setCandidateId(e.target.value)}
          required
        >
          <option value="">Selecciona un candidato</option>
          {candidates.map((c) => (
            <option key={c.id} value={c.id}>
              {c.name} (ID {c.id})
            </option>
          ))}
        </select>

        <label htmlFor="job">Descripción del cargo</label>
        <textarea
          id="job"
          rows={6}
          value={jobDescription}
          onChange={(e) => setJobDescription(e.target.value)}
          placeholder="Buscamos developer con experiencia en FastAPI y PostgreSQL"
          required
        />

        <button type="submit" disabled={loading}>
          {loading ? "Analizando..." : "Generar insight"}
        </button>
      </form>

      {error && <p role="alert">{error}</p>}
      {insight && <div style={styles.result}>{insight}</div>}
    </section>
  );
}

const styles = {
  page: {
    maxWidth: "720px",
    padding: "24px",
  },
  form: {
    display: "flex",
    flexDirection: "column",
    gap: "10px",
  },
  result: {
    marginTop: "24px",
    whiteSpace: "pre-wrap",
    textAlign: "left",
  },
};

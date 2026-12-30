import { useEffect, useState } from "react";
import { getInsightsStatus } from "../api/insightsApi";
import { errorMessage } from "../utils";

/** Muestra si la IA está conectada y cómo pegar la clave. */
export default function AiSetup() {
  const [status, setStatus] = useState(null);
  const [message, setMessage] = useState("");

  useEffect(() => {
    getInsightsStatus().then(setStatus).catch(() => {}); // la página ya avisa si no hay conexión
  }, []);

  const checkKey = async () => {
    try {
      const current = await getInsightsStatus();
      setStatus(current);
      setMessage(current.configured ? "" : "Todavía no encuentro la clave. Revisa que guardaste el archivo.");
    } catch (err) {
      setMessage(errorMessage(err, "No fue posible comprobar la clave"));
    }
  };

  if (!status) return null;

  return (
    <details className={`card setup ${status.configured ? "ready" : ""}`} open={!status.configured}>
      <summary>
        {status.configured
          ? `Usando ${status.provider} (${status.model}). Cambiar la clave`
          : "Falta conectar la IA. Es gratis con Gemini"}
      </summary>
      <ol>
        <li>Crea tu clave en <a href="https://aistudio.google.com/apikey" target="_blank" rel="noreferrer">aistudio.google.com/apikey</a>.</li>
        <li>Abre el archivo <code>project-root\services\api-fastapi\.env</code> y pégala después de <code>GEMINI_API_KEY=</code></li>
        <li>Guarda el archivo y comprueba aquí. No hace falta reiniciar.</li>
      </ol>
      <button className="btn small" onClick={checkKey}>Ya la pegué, comprobar</button>
      {message && <p role="alert">{message}</p>}
    </details>
  );
}

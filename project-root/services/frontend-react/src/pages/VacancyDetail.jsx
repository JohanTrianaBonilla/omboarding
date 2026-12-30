import { useEffect, useState } from "react";
import { Link, useNavigate, useParams, useSearchParams } from "react-router-dom";
import { deleteVacancy, getVacancy } from "../api/vacanciesApi";
import BlindToggle from "../components/BlindToggle";
import Icon from "../components/Icon";
import ProcessTab from "../components/ProcessTab";
import RankingTab from "../components/RankingTab";
import { errorMessage } from "../utils";

const TABS = { ranking: "Quién encaja", process: "Proceso", text: "Lo que buscas" };

export default function VacancyDetail() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [params, setParams] = useSearchParams();
  const tab = params.get("tab") in TABS ? params.get("tab") : "ranking";
  const [vacancy, setVacancy] = useState(null);
  const [blind, setBlind] = useState(() => localStorage.getItem("blind") === "true");
  const [confirming, setConfirming] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    getVacancy(id)
      .then(setVacancy)
      .catch((err) => setError(errorMessage(err, "No fue posible cargar la vacante")));
  }, [id]);

  const changeBlind = (value) => {
    localStorage.setItem("blind", value);
    setBlind(value);
  };

  const remove = async () => {
    try {
      await deleteVacancy(id);
      navigate("/vacancies");
    } catch (err) {
      setError(errorMessage(err, "No fue posible eliminar la vacante"));
    }
  };

  const goTo = (key) => setParams(key === "ranking" ? {} : { tab: key });

  return (
    <div>
      <Link className="back" to="/vacancies"><Icon name="back" />Todas las vacantes</Link>
      {error && <p className="notice" role="alert">{error}</p>}
      {vacancy && (
        <>
          <h1>{vacancy.title}</h1>
          <div className="tabbar">
            <div className="tabs" role="tablist">
              {Object.entries(TABS).map(([key, label]) => (
                <button key={key} role="tab" aria-selected={tab === key} onClick={() => goTo(key)}>{label}</button>
              ))}
            </div>
            {tab !== "text" && <BlindToggle checked={blind} onChange={changeBlind} hint="Oculta nombres y contacto" />}
          </div>

          {/* key: al activar el modo a ciegas se descarta lo que ya se había cargado con nombres */}
          {tab === "ranking" && <RankingTab key={`r${blind}`} vacancy={vacancy} blind={blind} />}
          {tab === "process" && <ProcessTab key={`p${blind}`} vacancy={vacancy} blind={blind} onSeeRanking={() => goTo("ranking")} />}
          {tab === "text" && (
            <div className="card stack">
              <p className="pre">{vacancy.description}</p>
              <div className="actions">
                <Link className="btn" to={`/vacancies/${id}/edit`}><Icon name="edit" />Editar</Link>
                {confirming ? (
                  <>
                    <button className="btn danger" onClick={remove}>Sí, eliminar con su proceso</button>
                    <button className="btn ghost" onClick={() => setConfirming(false)}>Cancelar</button>
                  </>
                ) : (
                  <button className="btn ghost" onClick={() => setConfirming(true)}><Icon name="trash" />Eliminar</button>
                )}
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}

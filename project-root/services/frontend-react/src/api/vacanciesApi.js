import api from "./axiosClient";

const data = (promise) => promise.then((res) => res.data);
const person = (vacancyId, candidateId) => `/vacancies/${vacancyId}/candidates/${candidateId}`;

export const getVacancies = () => data(api.get("/vacancies/"));
export const getVacancy = (id) => data(api.get(`/vacancies/${id}`));
export const saveVacancy = (id, body) => data(id ? api.put(`/vacancies/${id}`, body) : api.post("/vacancies/", body));
export const deleteVacancy = (id) => data(api.delete(`/vacancies/${id}`));

export const readDocument = (file) => {
  const formData = new FormData();
  formData.append("file", file);
  return data(api.post("/vacancies/read-document", formData, { headers: { "Content-Type": "multipart/form-data" } }));
};

export const getRanking = (id, params) => data(api.get(`/vacancies/${id}/ranking`, { params }));
export const getProcess = (id, params) => data(api.get(`/vacancies/${id}/process`, { params }));
export const exportUrl = (id, kind, params) =>
  `${api.defaults.baseURL}/vacancies/${id}/export/${kind}?${new URLSearchParams(params)}`;

export const getApplication = (vacancyId, candidateId) => data(api.get(person(vacancyId, candidateId)));
export const moveCandidate = (vacancyId, candidateId, stage) => data(api.put(person(vacancyId, candidateId), { stage }));
export const removeFromProcess = (vacancyId, candidateId) => data(api.delete(person(vacancyId, candidateId)));
export const evaluateCandidate = (vacancyId, candidateId, blind) =>
  data(api.post(`${person(vacancyId, candidateId)}/evaluate`, { blind }));
export const draftMessage = (vacancyId, candidateId, body) =>
  data(api.post(`${person(vacancyId, candidateId)}/message`, body));

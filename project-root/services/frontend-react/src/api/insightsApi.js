import api from "./axiosClient";

export const generateInsight = async (candidateId, jobDescription) => {
  const res = await api.post("/insights/", {
    candidate_id: candidateId,
    job_description: jobDescription,
  });
  return res.data.insight.response;
};

import api from "./axiosClient";

export const getInsightsStatus = async () => (await api.get("/insights/status")).data;

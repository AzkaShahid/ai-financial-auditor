import axios from "axios";

const api = axios.create({
  baseURL:
    import.meta.env.VITE_API_URL ||
    "http://127.0.0.1:8000",
  timeout: 15000,
});

export const getHealth = async () =>
  (await api.get("/health")).data;

export const getSummary = async () =>
  (await api.get("/api/analytics/summary")).data;

export const getAssessments = async (params = {}) =>
  (
    await api.get("/api/assessments", {
      params: { limit: 200, ...params },
    })
  ).data;

export const getAssessment = async (id) =>
  (await api.get(`/api/assessments/${id}`)).data;

export const uploadDocument = async (
  file,
  poLinks = {}
) => {
  const formData = new FormData();

  formData.append("file", file);

  formData.append(
    "confirmed_po_links",
    JSON.stringify(poLinks)
  );

  const response = await api.post(
    "/api/audit",
    formData,
    { timeout: 0 }
  );

  return response.data;
};

export const generateNarrative = async (id) =>
  (
    await api.post(
      `/api/assessments/${id}/narrative`,
      null,
      { timeout: 240000 }
    )
  ).data;

export const submitReview = async (id, data) =>
  (
    await api.post(
      `/api/assessments/${id}/review`,
      data
    )
  ).data;

export const getReviewHistory = async (id) =>
  (
    await api.get(
      `/api/assessments/${id}/reviews`
    )
  ).data;

export const getErrorMessage = (error) => {
  const detail = error.response?.data?.detail;

  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg).join(", ");
  }

  return (
    detail ||
    error.message ||
    "Something went wrong."
  );
};
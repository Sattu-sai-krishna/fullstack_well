import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const client = axios.create({ baseURL: API_BASE_URL });

export const analyzeSubmission = (payload) =>
  client.post("/api/analyze", payload).then((res) => res.data);

export const getHistory = (userName) =>
  client
    .get("/api/history", { params: userName ? { user_name: userName } : {} })
    .then((res) => res.data);

export const getSummary = () => client.get("/api/summary").then((res) => res.data);

export const deleteSubmission = (id) =>
  client.delete(`/api/submissions/${id}`).then((res) => res.data);

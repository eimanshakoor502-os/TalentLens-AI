import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://localhost:5000/api",
});

export async function analyzeResume(file, jobDescription) {
  const formData = new FormData();
  formData.append("resume", file);
  formData.append("job_description", jobDescription);

  const response = await api.post("/resumes/match", formData);
  return response.data;
}

export async function rankResumes(files, jobDescription) {
  const formData = new FormData();
  files.forEach((file) => formData.append("resumes", file));
  formData.append("job_description", jobDescription);

  const response = await api.post("/resumes/rank", formData);
  return response.data;
}

export async function getStats() {
  const response = await api.get("/stats");
  return response.data;
}

export async function getHistory() {
  const response = await api.get("/history");
  return response.data.history;
}

export async function clearHistory() {
  await api.delete("/history");
}

export default api;
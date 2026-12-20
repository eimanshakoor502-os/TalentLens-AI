import api from "./api";

export async function recommendJobs(file) {
  const formData = new FormData();
  formData.append("resume", file);

  const response = await api.post("/resumes/recommend", formData);
  return response.data.recommendations;
}
import axios from "axios";
const API = axios.create({ baseURL: "/api" });  // nginx will route /api/ to backend

API.interceptors.request.use(config => {
  const token = localStorage.getItem("access");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

export default API;


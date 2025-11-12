import axios from "axios";
const API = axios.create({ baseURL: "/api" });  // nginx will route /api/ to backend

let isRefreshing = false;
let failedQueue = [];

const processQueue = (error, token = null) => {
  failedQueue.forEach(prom => {
    if (error) {
      prom.reject(error);
    } else {
      prom.resolve(token);
    }
  });
  failedQueue = [];
};

API.interceptors.request.use(config => {
  const token = localStorage.getItem("access");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

API.interceptors.response.use(
  response => response,
  async error => {
    const originalRequest = error.config;

    // If error is 401 and we haven't tried to refresh yet
    if (error.response?.status === 401 && !originalRequest._retry) {
      if (isRefreshing) {
        // If already refreshing, queue this request
        return new Promise((resolve, reject) => {
          failedQueue.push({ resolve, reject });
        }).then(token => {
          originalRequest.headers.Authorization = `Bearer ${token}`;
          return API(originalRequest);
        }).catch(err => Promise.reject(err));
      }

      originalRequest._retry = true;
      isRefreshing = true;

      const refreshToken = localStorage.getItem("refresh");
      if (!refreshToken) {
        // No refresh token, logout
        localStorage.clear();
        window.location.href = "/login";
        return Promise.reject(error);
      }

      try {
        const response = await axios.post("/api/users/token/refresh/", {
          refresh: refreshToken
        });
        const { access } = response.data;
        localStorage.setItem("access", access);
        API.defaults.headers.common.Authorization = `Bearer ${access}`;
        processQueue(null, access);
        originalRequest.headers.Authorization = `Bearer ${access}`;
        return API(originalRequest);
      } catch (refreshError) {
        processQueue(refreshError, null);
        localStorage.clear();
        window.location.href = "/login";
        return Promise.reject(refreshError);
      } finally {
        isRefreshing = false;
      }
    }

    return Promise.reject(error);
  }
);

// AI helpers
export const ai = {
  classify: (text) => API.post("/ai/classify/", { text }).then(r => r.data),
  sentiment: (text) => API.post("/ai/sentiment/", { text }).then(r => r.data),
  chatbot: (message) => API.post("/ai/chatbot/", { message }).then(r => r.data),
};

// Reports helpers
export const reports = {
  summary: () => API.get("/reports/summary/").then(r => r.data),
  trends: (days = 30) => API.get(`/reports/trends/?days=${days}`).then(r => r.data),
  topCategories: () => API.get("/reports/top-categories/").then(r => r.data),
};

export default API;


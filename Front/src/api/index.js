import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

/* --------------------------------------------------
 🔐 Request Interceptor
 - 모든 요청에 JWT 자동 첨부
-------------------------------------------------- */
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('accessToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

/* --------------------------------------------------
 🚨 Response Interceptor
 - 401 / 403 발생 시 자동 로그아웃
 - 로그인 페이지로 강제 이동
-------------------------------------------------- */
let isLoggingOut = false;

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error.response?.status;

    if ((status === 401 || status === 403) && !isLoggingOut) {
      isLoggingOut = true;

      // 토큰 및 사용자 정보 제거
      localStorage.removeItem('accessToken');
      localStorage.removeItem('currentUser');

      // SPA 흐름 유지 + 뒤로가기 방지
      window.location.replace('/login');
    }

    return Promise.reject(error);
  }
);

export default api;

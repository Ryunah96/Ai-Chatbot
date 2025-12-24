import axios from 'axios';

const api = axios.create({
    baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api',
    headers: {
        'Content-Type': 'application/json',
    },
});

// Add request interceptor to inject Authorization header
api.interceptors.request.use(
    (config) => {
        const token = localStorage.getItem('accessToken');
        if (token) {
            config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
    },
    (error) => {
        return Promise.reject(error);
    }
);

// Add response interceptor to handle auth errors
api.interceptors.response.use(
    (response) => response,
    (error) => {
        // Prevent redirect loop if error occurs during login
        const isLoginRequest = error.config && error.config.url && error.config.url.includes('/auth/login/');
        
        if (!isLoginRequest && error.response && (error.response.status === 401 || error.response.status === 403)) {
            // Token invalid or expired - force logout
            localStorage.removeItem('accessToken');
            localStorage.removeItem('currentUser');
            window.location.href = '/'; // Redirect to login
        }
        return Promise.reject(error);
    }
);

export default api;

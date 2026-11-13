import axios from 'axios';
import router from '../router';
import { useAuthStore } from '../stores/authStore';

// En estos endpoints un 401 son credenciales incorrectas: lo muestra el formulario
const AUTH_LOGIN_URLS = ['/auth/login', '/auth/google'];

// Creamos la instancia de Axios con la URL base desde las variables de entorno de Vite
const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

//para el token, lo mejor seria almacenarlo en el localStorage ya que si se cierra el navegador o apaga el equipo, 
//el token no se pierde. Si se almacena en sessionStorage, se perderia.

// Agrega el token Bearer automaticamente en cada request
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');                    // o cambiar donde se almacena el token
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

//  Manejo uniforme de códigos de error HTTP 
api.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error.response ? error.response.status : null;

    if (status === 401 && !AUTH_LOGIN_URLS.includes(error.config?.url)) {
      // Limpiar sesión local y redirigir al login conservando la ruta actual
      useAuthStore().clearSession();
      const current = router.currentRoute.value;
      if (current.name !== 'login') {
        router.push({ name: 'login', query: { redirect: current.fullPath } });
      }
    } else if (status === 403) {
      console.error('Acceso denegado: No cuentas con los permisos necesarios.');
    } else if (status === 503) {
      // Modo mantenimiento activo por la API
      if (window.location.pathname !== '/maintenance') {
        window.location.href = '/maintenance';
      }
    }

    return Promise.reject(error);
  }
);

export default api;
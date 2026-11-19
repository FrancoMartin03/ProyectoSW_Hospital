import axios from 'axios';
import router from '../router';
import { useAuthStore } from '../stores/authStore';

// En estos endpoints un 401 son credenciales incorrectas: lo muestra el formulario
const AUTH_LOGIN_URLS = ['/auth/login', '/auth/google'];
// Un 401 de estos endpoints no dispara un refresh
const NO_REFRESH_URLS = [...AUTH_LOGIN_URLS, '/auth/refresh'];

// Refresh en curso: los 401 en paralelo esperan esta misma promesa en vez de refrescar cada uno
let refreshPromise = null;
const refreshTokens = () => {
  if (!refreshPromise) {
    refreshPromise = useAuthStore().refresh().finally(() => { refreshPromise = null; });
  }
  return refreshPromise;
};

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
  async (error) => {
    const status = error.response ? error.response.status : null;
    const original = error.config;

    // Token de acceso vencido: se refresca una sola vez y se reintenta el request con el token nuevo
    if (status === 401 && original && !NO_REFRESH_URLS.includes(original.url)
        && !original._retry && useAuthStore().refreshToken) {
      original._retry = true;
      try {
        const token = await refreshTokens();
        original.headers.Authorization = `Bearer ${token}`;
        // El refresh rotó el token: el logout tiene que revocar el nuevo, no el que ya se usó
        if (original.url === '/auth/logout') {
          original.data = { refresh_token: useAuthStore().refreshToken };
        }
        return api(original);
      } catch {
        // Si el refresh falla, sigue el flujo de 401 de abajo
      }
    }

    if (status === 401 && !AUTH_LOGIN_URLS.includes(original?.url)) {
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
      const msg = error.response?.data?.error;
      if (msg) {
        sessionStorage.setItem('maintenance_message', msg);
      }
      if (window.location.pathname !== '/maintenance') {
        window.location.href = '/maintenance';
      }
    }

    return Promise.reject(error);
  }
);

export default api;
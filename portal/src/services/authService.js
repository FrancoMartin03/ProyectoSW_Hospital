import api from './api';

export const authService = {
  // Login enviando JSON
  async login(credentials) {
    //credentials son el mail y la password del usuario
    const response = await api.post('/auth/login', credentials);
    return response.data;
  },

  // Obtener datos del usuario logueado mediante el Token Bearer
  async getMe() {
    const response = await api.get('/auth/me');
    return response.data; // Devuelve { id, nombre, apellido, email, rol, sector }
  },

  // Logout: si hay refresh token, se manda para que el backend también lo revoque
  async logout(refreshToken) {
    const body = refreshToken ? { refresh_token: refreshToken } : undefined;
    const response = await api.post('/auth/logout', body);
    return response.data;
  },

  // Canjea el refresh token por un token de acceso y un refresh token nuevos
  async refresh(refreshToken) {
    const response = await api.post('/auth/refresh', { refresh_token: refreshToken });
    return response.data;
  },

  //lama a la ruta de login con google, enviando el token de google
  async loginWithGoogle(credentials) {
    const response = await api.post('/auth/google', credentials); 
    return response.data;
  }
};
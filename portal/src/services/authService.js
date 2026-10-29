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

  // Logout
  async logout() {
    const response = await api.post('/auth/logout');
    return response.data;
  }
};
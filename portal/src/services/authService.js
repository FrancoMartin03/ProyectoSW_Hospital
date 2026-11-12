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
  },

  //lama a la ruta de login con google, enviando el token de google
  async loginWithGoogle(credentials) {
    const response = await api.post('/auth/google', credentials); 
    return response.data;
  }
};
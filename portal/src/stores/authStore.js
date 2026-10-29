import { defineStore } from 'pinia';
import { authService } from '../services/authService';

export const useAuthStore = defineStore('auth', {
  state: () => ({
    // Recupera del localStorage 
    token: localStorage.getItem('token') || null,
    user: JSON.parse(localStorage.getItem('user') || 'null'),
    loading: false,
    error: null,
  }),

  getters: {
    isAuthenticated: (state) => !!state.token,
    userRole: (state) => state.user?.rol || null,
    userSector: (state) => state.user?.sector || null,
  },

  actions: {
    // Iniciar sesión
    async login(credentials) {
      this.loading = true;
      this.error = null;
      try {
        const data = await authService.login(credentials);
        
        const token = data.token;
        
        if (token) {
          this.token = token;
          localStorage.setItem('token', token);
          
          // Traemos la información del usuario autenticado (/auth/me)
          await this.fetchUser();
        }
        return true;
      } catch (err) {
        this.error = err.response?.data?.error || 'Error al iniciar sesión';
        throw this.error;
      } finally {
        this.loading = false;
      }
    },

    // Consulta el perfil usando el JWT
    async fetchUser() {
      try {
        const userData = await authService.getMe();
        this.user = userData;
        localStorage.setItem('user', JSON.stringify(userData));
      } catch (err) {
        this.logout();
      }
    },

    // Cerrar sesión
    logout() {
      this.token = null;
      this.user = null;
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
  }
});
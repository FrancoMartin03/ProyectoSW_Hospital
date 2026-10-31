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
    userRole: (state) => {
      if (!state.user) return null;
      // Extrae 'rol' o 'role'
      const roleData = state.user.rol || state.user.role;
      if (typeof roleData === 'object' && roleData !== null) {
        return roleData.nombre || roleData.name || null;
      }
      return roleData || null;
    },
    userSector: (state) => state.user?.sector || null,
    
    hasPermission: (state) => (permissionName) => {
      if (!state.user || !state.user.permisos) return false;
      return state.user.permisos.includes(permissionName);
    }
  },

  actions: {
    // Iniciar sesión
    async login(credentials) {
      this.loading = true;
      this.error = null;
      try {
        const data = await authService.login(credentials);
        
        // El backend devuelve 'access_token' y 'user'
        const token = data.access_token;
        const user = data.user;
        
        if (token) {
          this.token = token;
          this.user = user;
          
          localStorage.setItem('token', token);
          localStorage.setItem('user', JSON.stringify(user));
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
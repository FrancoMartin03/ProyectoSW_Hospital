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
        this.error = err.response?.data?.error || err.response?.data?.message || 'Error al iniciar sesión';
        throw this.error;
      } finally {
        this.loading = false;
      }
    },

    // Iniciar sesión con Google 
    async loginWithGoogle(credential) {
      this.loading = true;
      this.error = null;
      try {
        // Llama al servicio que se comunica con el endpoint /api/auth/google del backend
        const data = await authService.loginWithGoogle({ credential });
        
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
        this.error = err.response?.data?.error || err.response?.data?.message || 'Error al autenticar con la cuenta de Google';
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

    // Borra la sesión local (estado y localStorage) sin navegar
    clearSession() {
      this.token = null;
      this.user = null;
      localStorage.removeItem('token');
      localStorage.removeItem('user');
    },

    // Cerrar sesión: revoca el token en el backend y borra la sesión aunque la llamada falle
    async logout() {
      try {
        if (this.token) await authService.logout();
      } catch (err) {
        // Si falla (token vencido, sin red), igual se cierra la sesión local
      } finally {
        this.clearSession();
        window.location.href = '/login';
      }
    }
  }
});
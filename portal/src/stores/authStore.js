import { defineStore } from 'pinia';
import { authService } from '../services/authService';

export const useAuthStore = defineStore('auth', {
  state: () => ({
    // Recupera del localStorage 
    token: localStorage.getItem('token') || null,
    refreshToken: localStorage.getItem('refresh_token') || null,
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
    userSectorId: (state) => state.user?.sector_id ?? null,
    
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
        this.setSession(data);
        await this.fetchUser();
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
        this.setSession(data);
        await this.fetchUser();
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
        const responseData = await authService.getMe();
        const userData = responseData?.user || responseData;
        if (!userData) return;
        this.user = userData;
        localStorage.setItem('user', JSON.stringify(userData));
      } catch (err) {
        this.clearSession();
      }
    },

    // Guarda la respuesta de login/Google/refresh: { access_token, refresh_token, user }
    setSession(data) {
      if (!data?.access_token) return;
      this.token = data.access_token;
      this.refreshToken = data.refresh_token || null;
      this.user = data.user;
      localStorage.setItem('token', this.token);
      if (this.refreshToken) localStorage.setItem('refresh_token', this.refreshToken);
      else localStorage.removeItem('refresh_token');
      localStorage.setItem('user', JSON.stringify(this.user));
    },

    // Canjea el refresh token por un par nuevo y devuelve el token de acceso nuevo
    async refresh() {
      const data = await authService.refresh(this.refreshToken);
      this.setSession(data);
      return this.token;
    },

    // Borra la sesión local (estado y localStorage) sin navegar
    clearSession() {
      this.token = null;
      this.refreshToken = null;
      this.user = null;
      localStorage.removeItem('token');
      localStorage.removeItem('refresh_token');
      localStorage.removeItem('user');
    },

    // Cerrar sesión: revoca los tokens en el backend y borra la sesión aunque la llamada falle
    async logout() {
      try {
        if (this.token) await authService.logout(this.refreshToken);
      } catch (err) {
        // Si falla (token vencido, sin red), igual se cierra la sesión local
      } finally {
        this.clearSession();
      }
    }
  }
});
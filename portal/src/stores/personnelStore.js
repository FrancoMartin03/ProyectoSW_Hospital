// src/stores/personnelStore.js
import { defineStore } from 'pinia';
import { personnelService } from '../services/personnelService';
import { useConfigStore } from './configStore';

export const usePersonnelStore = defineStore('personnel', {
  state: () => ({
    personnelList: [],
    totalPages: 1,
    currentPage: 1,
    perPage: useConfigStore().perPage || 10,
    loading: false,
    error: null,
  }),

  actions: {
    async fetchPersonnel(filters = {}) {
      this.loading = true;
      this.error = null;
      try {
        const params = {
          page: this.currentPage,
          per_page: this.perPage,
          ...filters
        };

        const data = await personnelService.getPersonnel(params);
        this.personnelList = data.personnel;
        this.totalPages = data.pages;
        this.currentPage = data.current_page;
      } catch (err) {
        this.error = err.response?.data?.error || 'Error al cargar el personal';
      } finally {
        this.loading = false;
      }
    },

    setPage(page) {
      if (page >= 1 && page <= this.totalPages) {
        this.currentPage = page;
      }
    }
  }
});
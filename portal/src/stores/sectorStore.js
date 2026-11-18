// src/stores/sectorStore.js
import { defineStore } from 'pinia';
import { sectorService } from '../services/sectorService';
import { useConfigStore } from './configStore';

export const useSectorStore = defineStore('sector', {
  state: () => ({
    sectorList: [],
    jefesFiltro: [],
    totalPages: 1,
    currentPage: 1,
    perPage: useConfigStore().perPage || 10,
    loading: false,
    error: null,
  }),

  actions: {
    async fetchSectors(filters = {}) {
      this.loading = true;
      this.error = null;
      try {
        const params = {
          page: this.currentPage,
          per_page: this.perPage,
          ...filters
        };

        const data = await sectorService.getSectors(params);
        
        // Mapeo con los nombres de clave de api_sectors.py
        this.sectorList = data.sectores || [];
        this.jefesFiltro = data.jefes_filtro || [];
        this.totalPages = data.pages || 1;
        this.currentPage = data.current_page || 1;
        
        return data;
      } catch (err) {
        this.error = err.response?.data?.error || 'Error al cargar los sectores';
        throw err;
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
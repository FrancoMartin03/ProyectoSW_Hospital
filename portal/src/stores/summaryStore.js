// src/stores/summaryStore.js
import { defineStore } from 'pinia';
import { summaryService } from '../services/summaryService';
import { useConfigStore } from './configStore';

export const useSummaryStore = defineStore('summary', {
  state: () => ({
    resumenList: [],
    totales: null,
    totalPages: 1,
    currentPage: 1,
    perPage: useConfigStore().perPage || 10,
    loading: false,
    error: null,
  }),

  actions: {
    async fetchSummary(type, filters = {}) {
      this.loading = true;
      this.error = null;
      try {
        const params = {
          page: this.currentPage,
          per_page: this.perPage,
          ...filters
        };

        const data = await summaryService.getSummary(type, params);
        
        // Mapeo con las claves devueltas por api_summary.py
        this.resumenList = data.resumen || [];
        this.totales = data.totales || null;
        this.totalPages = data.pages || 1;
        this.currentPage = data.current_page || 1;

        return data;
      } catch (err) {
        this.error = err.response?.data?.error || 'Error al cargar los datos del resumen';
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
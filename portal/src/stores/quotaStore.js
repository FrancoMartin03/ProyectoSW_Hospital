import { defineStore } from 'pinia';
import { quotaService } from '../services/quotaService';

export const useQuotaStore = defineStore('quota', {
    state: () => ({
        quotaList: [],
        totalPages: 1,
        currentPage: 1,
        perPage: 25,
        loading: false,
        error: null,
    }),

    actions: {
        async fetchQuotas(filters = {}) {
            this.loading = true;
            this.error = null;
            try {
                const params = {
                    page: this.currentPage,
                    per_page: this.perPage,
                    ...filters
                };

                const data = await quotaService.getQuotas(params);
                // Guarda los cupos recibidos para que Vue pueda dibujar las filas.
                this.quotaList = data.items || [];
                
                this.totalPages = data.pages || 1;
                this.perPage = data.per_page || 25;
                this.currentPage = data.page || 1;
                
                return data;
            }
            catch (err) {
                this.error = err.response?.data?.error || 'Error al cargar los cupos';
                throw err;
            }
            finally {
                this.loading = false;
            }
        },
        
        setPage(page) {
            if (page >= 1 && page <= this.totalPages) {
                this.currentPage = page;
            }
        },

    
    },
});
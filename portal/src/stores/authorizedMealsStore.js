import { defineStore } from 'pinia';
import { authorizedMealsService } from '../services/authorizedMealsService';
import { useConfigStore } from './configStore';

export const useAuthorizedMealsStore = defineStore('authorizedMeals', {
  // Estado del listado, su paginación y la exportación CSV.
  state: () => ({
    meals: [],
    metadata: { sectores: [], tipos_comida: [] },
    pagination: {
      total: 0,
      pages: 1,
      current_page: 1,
      per_page: useConfigStore().perPage || 10
    },
    loading: false,
    error: '',
    exporting: false,
    exportError: '',
    requestId: 0
  }),

  actions: {
    async fetchAuthorizedMeals(params = {}) {
      // Evita que una respuesta antigua reemplace los resultados de filtros más recientes.
      const requestId = ++this.requestId;
      this.loading = true;
      this.error = '';

      try {
        const result = await authorizedMealsService.getAuthorizedMeals(params);
        if (requestId !== this.requestId) return;

        this.meals = result.comidas || [];
        this.metadata.sectores = result.sectores || [];
        this.metadata.tipos_comida = result.tipos_comida || [];
        this.pagination.total = result.pagination.total;
        this.pagination.pages = result.pagination.pages;
        this.pagination.current_page = result.pagination.current_page;
        this.pagination.per_page = result.pagination.per_page;
      } catch (requestError) {
        if (requestId === this.requestId) {
          this.meals = [];
          this.error = requestError.response?.data?.error || 'No se pudieron cargar las solicitudes autorizadas.';
        }
      } finally {
        if (requestId === this.requestId) this.loading = false;
      }
    },

    cancelAuthorizedMealsRequest() {
      // Invalida una consulta pendiente si se intenta aplicar el filtro sin fecha.
      this.requestId += 1;
      this.loading = false;
    },

    async exportAuthorizedMealsCsv(params = {}, filename = 'comidas_autorizadas.csv') {
      this.exporting = true;
      this.exportError = '';

      try {
        await authorizedMealsService.downloadAuthorizedMealsCsv(params, filename);
      } catch (requestError) {
        this.exportError = requestError.message || 'No se pudo exportar el archivo CSV.';
      } finally {
        this.exporting = false;
      }
    }
  }
});

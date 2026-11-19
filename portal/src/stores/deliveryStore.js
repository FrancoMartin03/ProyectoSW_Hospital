import { defineStore } from 'pinia';
import { deliveryService } from '../services/deliveryService';
import { useConfigStore } from './configStore';

export const useDeliveryStore = defineStore('deliveries', {
  // El listado y el resumen conservan su propio estado para no pisarse entre sí.
  state: () => ({
    deliveries: [],
    deliveryMetadata: { sectores: [], tipos_comida: [] },
    deliveryPagination: {
      total: 0,
      pages: 1,
      current_page: 1,
      per_page: useConfigStore().perPage || 10
    },
    deliveriesLoading: false,
    deliveriesError: '',
    summary: [],
    summaryMetadata: { sectores: [], tipos_comida: [] },
    summaryLoading: false,
    summaryError: '',
    deliveriesRequestId: 0,
    summaryRequestId: 0
  }),

  actions: {
    async fetchDeliveries(params = {}) {
      // Solo la respuesta de la consulta más reciente puede actualizar el estado.
      const requestId = ++this.deliveriesRequestId;
      this.deliveriesLoading = true;
      this.deliveriesError = '';

      try {
        const result = await deliveryService.getDeliveries(params);
        if (requestId !== this.deliveriesRequestId) return;

        this.deliveries = result.deliveries || [];
        this.deliveryMetadata.sectores = result.sectores || [];
        this.deliveryMetadata.tipos_comida = result.tipos_comida || [];
        this.deliveryPagination.total = result.total;
        this.deliveryPagination.pages = result.pages;
        this.deliveryPagination.current_page = result.current_page;
        this.deliveryPagination.per_page = result.per_page;
      } catch (requestError) {
        if (requestId === this.deliveriesRequestId) {
          this.deliveriesError = requestError.response?.data?.error || 'No se pudieron cargar las entregas.';
        }
      } finally {
        if (requestId === this.deliveriesRequestId) this.deliveriesLoading = false;
      }
    },

    async fetchSummary(params = {}) {
      // Usa un contador independiente del listado, porque son recursos distintos.
      const requestId = ++this.summaryRequestId;
      this.summaryLoading = true;
      this.summaryError = '';

      try {
        const result = await deliveryService.summary(params);
        if (requestId !== this.summaryRequestId) return;

        this.summary = result.summary || [];
        this.summaryMetadata.sectores = result.sectores || [];
        this.summaryMetadata.tipos_comida = result.tipos_comida || [];
      } catch (requestError) {
        if (requestId === this.summaryRequestId) {
          this.summary = [];
          this.summaryError = requestError.response?.data?.error || 'No se pudo cargar el resumen de entregas.';
        }
      } finally {
        if (requestId === this.summaryRequestId) this.summaryLoading = false;
      }
    }
  }
});

/** Estado y consultas que alimentan el resumen y las entregas recientes del turno. */
import { computed, ref } from 'vue';
import { deliveryService } from '../services/deliveryService';

/** Administra la apertura del modal y la carga de sus dos vistas de turno. */
export function useDeliveryTurnTools({ authStore, todayAsISODate, onApiConnected, onRequestError }) {
  const toolsOpen = ref(false);
  const activeTool = ref('');
  const toolsLoading = ref(false);
  const toolsError = ref('');
  const daySummary = ref([]);
  const recentDeliveries = ref([]);
  const summaryTotals = computed(() => daySummary.value.reduce((totals, row) => ({
    authorized: totals.authorized + Number(row.total_autorizados || 0),
    delivered: totals.delivered + Number(row.total_entregados || 0)
  }), { authorized: 0, delivered: 0 }));

  /** Alterna el modal y reinicia la selección al abrirlo. */
  function toggleTools() {
    toolsOpen.value = !toolsOpen.value;
    activeTool.value = '';
    if (toolsOpen.value) toolsError.value = '';
  }

  /** Cierra el modal y limpia la selección y el error visible. */
  function closeTools() {
    toolsOpen.value = false;
    activeTool.value = '';
    toolsError.value = '';
  }

  /** Carga los totales de comidas autorizadas y entregadas para hoy. */
  async function openSummary() {
    if (!authStore.hasPermission('delivery_summary')) return;
    activeTool.value = 'summary';
    toolsLoading.value = true;
    toolsError.value = '';
    try {
      const result = await deliveryService.summary({ fecha: todayAsISODate() });
      daySummary.value = result.summary || [];
      onApiConnected();
    } catch (error) {
      toolsError.value = onRequestError(error, 'No se pudo cargar el resumen de hoy.');
    } finally {
      toolsLoading.value = false;
    }
  }

  /** Carga las ocho entregas más recientes correspondientes a hoy. */
  async function openRecentDeliveries() {
    if (!authStore.hasPermission('delivery_index')) return;
    activeTool.value = 'recent';
    toolsLoading.value = true;
    toolsError.value = '';
    try {
      const today = todayAsISODate();
      const result = await deliveryService.getDeliveries({
        page: 1,
        per_page: 8,
        fecha_desde: today,
        fecha_hasta: today
      });
      recentDeliveries.value = result.deliveries || [];
      onApiConnected();
    } catch (error) {
      toolsError.value = onRequestError(error, 'No se pudieron cargar las entregas recientes.');
    } finally {
      toolsLoading.value = false;
    }
  }

  return {
    toolsOpen,
    activeTool,
    toolsLoading,
    toolsError,
    daySummary,
    recentDeliveries,
    summaryTotals,
    toggleTools,
    closeTools,
    openSummary,
    openRecentDeliveries
  };
}

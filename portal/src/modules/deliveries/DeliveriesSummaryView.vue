<template>
  <div class="p-4 md:p-6 space-y-6 text-hospital-text">
    <header class="anim-rise bg-hospital-secondary border border-hospital-border rounded-2xl shadow-xl p-4 sm:p-5 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4" style="--d: 0ms">
      <div class="min-w-0">
        <h1 class="text-xl font-bold text-hospital-strong mb-1">Resumen de entregas</h1>
        <p class="text-sm text-hospital-muted m-0">Dividido por tipo de comida y menú. Además se comparan las comidas autorizadas vs las entregadas</p>
      </div>
    </header>

    <DeliveriesFilters
      class="anim-rise"
      style="--d: 90ms"
      :filters="filters"
      :metadata="metadata"
      date-mode="single"
      @update:filters="updateFilters"
      @filter="loadSummary"
      @reset="resetFilters"
    />

    <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
      <article class="anim-card bg-hospital-secondary border border-hospital-border rounded-2xl shadow-xl p-5 flex items-center justify-between gap-4" style="--i: 0">
        <div class="flex items-center gap-3">
          <i class="bi bi-check2-circle text-2xl text-hospital-accent" aria-hidden="true"></i>
          <p class="text-sm font-semibold text-hospital-subtle m-0">Comidas autorizadas</p>
        </div>
        <p class="text-3xl font-bold text-hospital-accent m-0" aria-live="polite">{{ totalAuthorized }}</p>
      </article>
      <article class="anim-card bg-hospital-secondary border border-hospital-border rounded-2xl shadow-xl p-5 flex items-center justify-between gap-4" style="--i: 1">
        <div class="flex items-center gap-3">
          <i class="bi bi-box-seam text-2xl text-hospital-accent" aria-hidden="true"></i>
          <p class="text-sm font-semibold text-hospital-subtle m-0">Comidas entregadas</p>
        </div>
        <p class="text-3xl font-bold text-hospital-accent m-0" aria-live="polite">{{ totalDelivered }}</p>
      </article>
    </div>

    <section class="anim-rise bg-hospital-secondary border border-hospital-border rounded-2xl shadow-xl overflow-hidden" style="--d: 180ms" aria-label="Totales por comida y menú">

      <div v-if="loading" class="anim-rise p-10 text-center text-sm text-hospital-accent" role="status">
        Cargando resumen...
      </div>

      <div v-else-if="error" class="anim-rise m-5 p-4 rounded-xl border border-red-800 light:border-red-300 bg-red-950/50 light:bg-red-100 text-red-200 light:text-red-700 text-sm" role="alert">
        {{ error }}
        <button
          type="button"
          class="ml-3 text-hospital-accent hover:text-hospital-accent-hover underline underline-offset-2"
          @click="loadSummary"
        >
          Reintentar
        </button>
      </div>

      <div v-else class="anim-rise hidden md:block overflow-x-auto">
        <table class="w-full text-left border-collapse">
          <thead>
            <tr class="bg-hospital-primary/80 text-xs uppercase tracking-wider text-hospital-accent border-b border-hospital-border">
              <th class="py-3.5 px-5 font-bold">Tipo de comida</th>
              <th class="py-3.5 px-5 font-bold">Tipo de menú</th>
              <th class="py-3.5 px-5 text-center font-bold">Autorizadas</th>
              <th class="py-3.5 px-5 text-center font-bold">Entregadas</th>
            </tr>
          </thead>
          <TransitionGroup tag="tbody" name="summary-row" appear class="divide-y divide-hospital-border/40 text-sm">
            <tr
              v-for="(row, index) in summary"
              :key="`${row.tipo_comida}-${row.tipo_menu}`"
              :style="{ '--i': index }"
              class="hover:bg-hospital-accent/5 transition-colors"
            >
              <td class="py-3.5 px-4 font-medium text-hospital-strong">{{ row.tipo_comida }}</td>
              <td class="py-3.5 px-4 font-medium text-hospital-strong">{{ row.tipo_menu }}</td>
              <td class="py-3.5 px-4 text-center font-semibold text-hospital-strong">{{ row.total_autorizados }}</td>
              <td class="py-3.5 px-4 text-center font-semibold text-hospital-strong">{{ row.total_entregados }}</td>
            </tr>
            <tr v-if="summary.length === 0" key="empty">
              <td colspan="4" class="py-10 px-5 text-center text-sm text-hospital-muted">
                No hay solicitudes autorizadas para los filtros seleccionados.
              </td>
            </tr>
          </TransitionGroup>
        </table>
      </div>
    </section>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive } from 'vue';
import { storeToRefs } from 'pinia';
import { useDeliveryStore } from '../../stores/deliveryStore';
import DeliveriesFilters from './DeliveriesFilters.vue';

const deliveryStore = useDeliveryStore();
const { summary, summaryMetadata: metadata, summaryLoading: loading, summaryError: error } = storeToRefs(deliveryStore);

function todayAsISODate() {
  const now = new Date();
  const localDate = new Date(now.getTime() - now.getTimezoneOffset() * 60000);
  return localDate.toISOString().slice(0, 10);
}

const filters = reactive({
  fecha: todayAsISODate(),
  sector_id: '',
  tipo_comida: ''
});

// Los totales se derivan de las filas del resumen devuelto por la API.
const totalAuthorized = computed(() =>
  summary.value.reduce((total, row) => total + Number(row.total_autorizados || 0), 0)
);

const totalDelivered = computed(() =>
  summary.value.reduce((total, row) => total + Number(row.total_entregados || 0), 0)
);

function updateFilters(updatedFilters) {
  Object.assign(filters, updatedFilters);
}

function resetFilters() {
  filters.fecha = todayAsISODate();
  filters.sector_id = '';
  filters.tipo_comida = '';
  loadSummary();
}

function loadSummary() {
  // El componente envía los filtros actuales al store al aplicar o restablecerlos.
  const params = {
    fecha: filters.fecha,
    sector: filters.sector_id || undefined,
    tipo_comida: filters.tipo_comida || undefined
  };

  return deliveryStore.fetchSummary(params);
}

onMounted(loadSummary);
</script>

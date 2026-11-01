<template>
  <div class="p-4 md:p-6 space-y-6 text-[#e2e8f0]">
    <header class="bg-[#0d3330] border border-[#164e4b] rounded-2xl shadow-xl p-5">
      <h4 class="text-lg font-bold uppercase tracking-wider text-white m-0">Listado de Entregas</h4>
      <p class="text-[11px] text-gray-400 m-0">
        Consultá las comidas entregadas y filtrá por fechas, sector o tipo de comida.
      </p>
    </header>

    <DeliveriesFilters
      :filters="filters"
      :metadata="metadata"
      @update:filters="updateFilters"
      @filter="applyFilters"
      @reset="resetFilters"
    />

    <section class="bg-[#0d3330] border border-[#164e4b] rounded-2xl shadow-xl overflow-hidden">
      <div class="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-2 p-5 border-b border-[#164e4b]">
        <h2 class="text-sm font-bold text-white m-0">Entregas registradas</h2>
        <span class="text-xs text-[#94a3b8]">
          {{ pagination.total }} {{ pagination.total === 1 ? 'resultado' : 'resultados' }}
        </span>
      </div>

      <div v-if="loading" class="p-10 text-center text-sm text-[#94a3b8]" role="status">
        Cargando entregas...
      </div>

      <div v-else-if="error" class="m-5 p-4 rounded-xl border border-red-800 bg-red-950/50 text-red-200 text-sm" role="alert">
        {{ error }}
        <button
          type="button"
          class="ml-3 underline underline-offset-2"
          @click="loadDeliveries"
        >
          Reintentar
        </button>
      </div>

      <div v-else-if="deliveries.length === 0" class="p-10 text-center text-sm text-[#94a3b8]">
        No se encontraron entregas con los filtros seleccionados.
      </div>

      <div v-else class="overflow-x-auto">
        <table class="w-full text-left border-collapse">
          <thead>
            <tr class="bg-[#051614]/80 text-xs uppercase tracking-wider text-[#3bf4c7] border-b border-[#164e4b]">
              <th class="py-3.5 px-5 font-bold">Fecha de retiro</th>
              <th class="py-3.5 px-5 font-bold">Sector</th>
              <th class="py-3.5 px-5 font-bold">Tipo de comida</th>
              <th class="py-3.5 px-5 font-bold">DNI responsable</th>
              <th class="py-3.5 px-5 text-right font-bold">Detalle</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-[#164e4b]/40 text-sm">
            <tr
              v-for="delivery in deliveries"
              :key="delivery.entrega_id"
              class="hover:bg-[#3bf4c7]/5 transition-colors"
            >
              <td class="py-3.5 px-5 text-white">{{ delivery.fecha_retiro }}</td>
              <td class="py-3.5 px-5 text-[#cbd5e1]">{{ delivery.sector }}</td>
              <td class="py-3.5 px-5 text-[#cbd5e1]">{{ delivery.tipo_comida || '—' }}</td>
              <td class="py-3.5 px-5 font-mono text-[#cbd5e1]">
                {{ delivery.responsable_dni || '—' }}
              </td>
              <td class="py-3.5 px-5 text-right">
                <RouterLink
                  :to="{ name: 'delivery-detail', params: { id: delivery.entrega_id } }"
                  class="inline-flex items-center gap-2 px-3 py-2 rounded-lg border border-[#164e4b] text-[#3bf4c7] hover:bg-[#164e4b]/50 transition-colors"
                  :aria-label="`Ver detalle de la entrega ${delivery.entrega_id}`"
                >
                  <i class="bi bi-eye" aria-hidden="true"></i>
                </RouterLink>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <nav
        v-if="!loading && !error && pagination.pages > 1"
        class="flex items-center justify-between gap-3 p-4 border-t border-[#164e4b]"
        aria-label="Paginación de entregas"
      >
        <button
          type="button"
          class="px-3 py-2 rounded-lg border border-[#164e4b] text-sm text-white disabled:opacity-40 disabled:cursor-not-allowed hover:bg-[#164e4b]/50"
          :disabled="pagination.current_page <= 1"
          @click="changePage(pagination.current_page - 1)"
        >
          Anterior
        </button>
        <span class="text-xs text-[#94a3b8]">
          Página {{ pagination.current_page }} de {{ pagination.pages }}
        </span>
        <button
          type="button"
          class="px-3 py-2 rounded-lg border border-[#164e4b] text-sm text-white disabled:opacity-40 disabled:cursor-not-allowed hover:bg-[#164e4b]/50"
          :disabled="pagination.current_page >= pagination.pages"
          @click="changePage(pagination.current_page + 1)"
        >
          Siguiente
        </button>
      </nav>
    </section>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue';
import { RouterLink } from 'vue-router';
import { deliveryService } from '../../services/deliveryService';
import DeliveriesFilters from './DeliveriesFilters.vue';

const filters = reactive({
  fecha_desde: '',
  fecha_hasta: '',
  sector_id: '',
  tipo_comida: ''
});

const metadata = reactive({
  sectores: [],
  tipos_comida: []
});

const deliveries = ref([]);
const loading = ref(false);
const error = ref('');
const pagination = reactive({
  total: 0,
  pages: 1,
  current_page: 1,
  per_page: 25
});

async function loadDeliveries() {
  loading.value = true;
  error.value = '';

  const params = {
    page: pagination.current_page,
    per_page: pagination.per_page,
    fecha_desde: filters.fecha_desde || undefined,
    fecha_hasta: filters.fecha_hasta || undefined,
    sector_id: filters.sector_id ? Number(filters.sector_id) : undefined,
    tipo_comida: filters.tipo_comida || undefined
  };

  try {
    const result = await deliveryService.getDeliveries(params);
    deliveries.value = result.deliveries;
    metadata.sectores = result.sectores;
    metadata.tipos_comida = result.tipos_comida;
    pagination.total = result.total;
    pagination.pages = result.pages;
    pagination.current_page = result.current_page;
    pagination.per_page = result.per_page;
  } catch (requestError) {
    error.value = requestError.response?.data?.error || 'No se pudieron cargar las entregas.';
  } finally {
    loading.value = false;
  }
}

function applyFilters() {
  pagination.current_page = 1;
  loadDeliveries();
}

function updateFilters(updatedFilters) {
  Object.assign(filters, updatedFilters);
}

function resetFilters() {
  filters.fecha_desde = '';
  filters.fecha_hasta = '';
  filters.sector_id = '';
  filters.tipo_comida = '';
  pagination.current_page = 1;
  loadDeliveries();
}

function changePage(page) {
  pagination.current_page = page;
  loadDeliveries();
}

onMounted(loadDeliveries);
</script>

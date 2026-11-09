<template>
  <div class="p-4 md:p-6 space-y-6 text-hospital-text">
    <header class="bg-hospital-secondary border border-hospital-border rounded-2xl shadow-xl p-5">
      <h4 class="text-lg font-bold uppercase tracking-wider text-hospital-strong m-0">Listado de Entregas</h4>
      <p class="text-[11px] text-hospital-muted m-0">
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

    <!--Listado o error/cargando-->
    <section class="bg-hospital-secondary border border-hospital-border rounded-2xl shadow-xl overflow-hidden">

      <div v-if="loading" class="p-10 text-center text-sm text-hospital-accent" role="status">
        Cargando entregas...
      </div>

      <div v-else-if="error" class="m-5 p-4 rounded-xl border border-red-800 light:border-red-300 bg-red-950/50 light:bg-red-100 text-red-200 light:text-red-700 text-sm" role="alert">
        {{ error }}
        <button
          type="button"
          class="ml-3 underline underline-offset-2 text-hospital-accent hover:text-hospital-accent-hover"
          @click="loadDeliveries"
        >
          Reintentar
        </button>
      </div>

      <div v-else-if="deliveries.length === 0" class="p-10 text-center text-sm text-hospital-muted">
        No se encontraron entregas con los filtros seleccionados.
      </div>

      <div v-else class="hidden md:block overflow-x-auto">
        <table class="w-full text-left border-collapse">
          <thead>
            <tr class="bg-hospital-primary/80 text-xs uppercase tracking-wider text-hospital-accent border-b border-hospital-border">
              <th class="py-3.5 px-5 font-bold">Fecha de retiro</th>
              <th class="py-3.5 px-5 font-bold">Sector</th>
              <th class="py-3.5 px-5 font-bold">Tipo de comida</th>
              <th class="py-3.5 px-5 font-bold">DNI responsable</th>
              <th class="py-3.5 px-5 text-center font-bold">Detalle</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-hospital-border/40 text-sm">
            <tr
              v-for="delivery in deliveries"
              :key="delivery.entrega_id"
              class="hover:bg-hospital-accent/5 transition-colors"
            >
              <td class="py-3.5 px-4 font-medium text-hospital-strong">{{ delivery.fecha_retiro }}</td>
              <td class="py-3 px-4 text-hospital-subtle font-medium">{{ delivery.sector }}</td>
              <td class="py-3 px-4 text-hospital-subtle font-medium">{{ delivery.tipo_comida || '—' }}</td>
              <td class="py-3.5 px-4 font-mono text-hospital-subtle">
                {{ delivery.responsable_dni || '—' }}
              </td>
              <td class="py-3.5 px-4 text-center">
                <button
                  v-if="authStore.hasPermission('listar_entregas_detalle')"
                  type="button"
                  class="delivery-detail-button icon-btn icon-btn-edit p-2 text-hospital-accent bg-hospital-primary border border-hospital-border hover:bg-hospital-accent/10 hover:border-hospital-accent/50 rounded-xl transition-[transform,background-color,border-color,box-shadow] duration-[250ms] [transition-timing-function:cubic-bezier(0.34,1.56,0.64,1)] hover:-translate-y-0.5 hover:scale-[1.08] active:translate-y-0 active:scale-[0.88] shadow-sm cursor-pointer inline-flex items-center justify-center"
                  @click="openDeliveryDetail(delivery.entrega_id)"
                  :aria-label="`Ver detalle de la entrega ${delivery.entrega_id}`"
                >
                  <i class="bi bi-eye text-sm" aria-hidden="true"></i>
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Vista de tarjetas para dispositivos móviles -->
      <div v-if="!loading && !error && deliveries.length > 0" class="block md:hidden p-4 space-y-3">
        <article
          v-for="delivery in deliveries"
          :key="delivery.entrega_id"
          class="bg-hospital-primary border border-hospital-border rounded-xl p-4 shadow-md space-y-3 transition-all active:border-hospital-accent"
        >
          <div class="flex justify-between items-start gap-2">
            <div class="min-w-0">
              <span class="text-xs font-mono text-hospital-accent font-bold">
                Entrega #{{ delivery.entrega_id }}
              </span>
              <h3 class="text-hospital-strong font-bold text-base m-0 mt-0.5">
                {{ delivery.tipo_comida || 'Comida no especificada' }}
              </h3>
            </div>
            <button
              v-if="authStore.hasPermission('listar_entregas_detalle')"
              type="button"
              class="delivery-detail-button icon-btn icon-btn-edit p-2 text-hospital-accent bg-hospital-primary border border-hospital-border hover:bg-hospital-accent/10 hover:border-hospital-accent/50 rounded-xl transition-[transform,background-color,border-color,box-shadow] duration-[250ms] [transition-timing-function:cubic-bezier(0.34,1.56,0.64,1)] hover:-translate-y-0.5 hover:scale-[1.08] active:translate-y-0 active:scale-[0.88] shadow-sm cursor-pointer shrink-0"
              @click="openDeliveryDetail(delivery.entrega_id)"
              :aria-label="`Ver detalle de la entrega ${delivery.entrega_id}`"
            >
              <i class="bi bi-eye text-sm" aria-hidden="true"></i>
            </button>
          </div>

          <div class="grid grid-cols-2 gap-2 text-xs pt-2 border-t border-hospital-border/60">
            <div>
              <span class="text-hospital-muted block">Fecha de retiro:</span>
              <span class="text-hospital-strong font-medium">{{ delivery.fecha_retiro }}</span>
            </div>
            <div>
              <span class="text-hospital-muted block">Sector:</span>
              <span class="text-hospital-strong font-medium truncate">{{ delivery.sector }}</span>
            </div>
            <div class="col-span-2 pt-1">
              <span class="text-hospital-muted block">DNI responsable:</span>
              <span class="text-hospital-strong font-medium font-mono">{{ delivery.responsable_dni || '—' }}</span>
            </div>
          </div>
        </article>
      </div>

      <!--Paginacion-->
      <nav
        v-if="!loading && !error && pagination.pages > 1"
        class="flex items-center justify-between gap-3 p-4 border-t border-hospital-border"
        aria-label="Paginación de entregas"
      >
        <button
          type="button"
          class="px-3 py-2 rounded-lg border border-hospital-border text-sm text-hospital-strong disabled:opacity-40 disabled:cursor-not-allowed hover:bg-hospital-border/25 hover:border-hospital-accent/50"
          :disabled="pagination.current_page <= 1"
          @click="changePage(pagination.current_page - 1)"
        >
          Anterior
        </button>
        <span class="text-xs text-hospital-muted">
          Página {{ pagination.current_page }} de {{ pagination.pages }}
        </span>
        <button
          type="button"
          class="px-3 py-2 rounded-lg border border-hospital-border text-sm text-hospital-strong disabled:opacity-40 disabled:cursor-not-allowed hover:bg-hospital-border/25 hover:border-hospital-accent/50"
          :disabled="pagination.current_page >= pagination.pages"
          @click="changePage(pagination.current_page + 1)"
        >
          Siguiente
        </button>
      </nav>
    </section>
  </div>

  <DeliveryDetailModal
    :is-open="isDetailModalOpen"
    :delivery-id="selectedDeliveryId"
    @close="closeDeliveryDetail"
  />
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue';
import { deliveryService } from '../../services/deliveryService';
import DeliveriesFilters from './DeliveriesFilters.vue';
import DeliveryDetailModal from './DeliveryDetailModal.vue';
import { useAuthStore } from '../../stores/authStore';

const authStore = useAuthStore();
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
const isDetailModalOpen = ref(false);
const selectedDeliveryId = ref(null);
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

function openDeliveryDetail(deliveryId) {
  selectedDeliveryId.value = deliveryId;
  isDetailModalOpen.value = true;
}

function closeDeliveryDetail() {
  isDetailModalOpen.value = false;
  selectedDeliveryId.value = null;
}

onMounted(loadDeliveries);
</script>

<style scoped>
.delivery-detail-button:hover i {
  animation: eyeBlink 0.6s ease;
}

.delivery-detail-button i {
  display: inline-block;
  transform-origin: center;
  -webkit-text-stroke: 0.25px currentColor;
}

@keyframes eyeBlink {
  0%, 40%, 55%, 100% { transform: scaleY(1); }
  47% { transform: scaleY(0.1); }
}

@media (prefers-reduced-motion: reduce) {
  .delivery-detail-button:hover i {
    animation: none;
  }
}
</style>

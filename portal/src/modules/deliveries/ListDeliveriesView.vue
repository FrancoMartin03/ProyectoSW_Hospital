<template>
  <div class="p-4 md:p-6 space-y-6 text-hospital-text">
    <header class="anim-rise bg-hospital-secondary border border-hospital-border rounded-2xl shadow-xl p-5" style="--d: 0ms">
      <h4 class="text-lg font-bold uppercase tracking-wider text-hospital-strong m-0">Listado de Entregas</h4>
      <p class="text-[11px] text-hospital-muted m-0">
        Consultá las comidas entregadas y filtrá por fechas, sector o tipo de comida.
      </p>
    </header>

    <DeliveriesFilters
      class="anim-rise"
      style="--d: 90ms"
      :filters="filters"
      :metadata="metadata"
      @update:filters="updateFilters"
      @filter="applyFilters"
      @reset="resetFilters"
    />

    <!--Listado o error/cargando-->
    <section class="anim-rise bg-hospital-secondary border border-hospital-border rounded-2xl shadow-xl overflow-hidden" style="--d: 180ms">

      <div v-if="loading" class="anim-rise p-10 text-center text-sm text-hospital-accent" role="status">
        Cargando entregas...
      </div>

      <div v-else-if="error" class="anim-rise m-5 p-4 rounded-xl border border-red-800 light:border-red-300 bg-red-950/50 light:bg-red-100 text-red-200 light:text-red-700 text-sm" role="alert">
        {{ error }}
        <button
          type="button"
          class="ml-3 underline underline-offset-2 text-hospital-accent hover:text-hospital-accent-hover"
          @click="loadDeliveries"
        >
          Reintentar
        </button>
      </div>

      <div v-else-if="deliveries.length === 0" class="anim-rise p-10 text-center text-sm text-hospital-muted">
        No se encontraron entregas con los filtros seleccionados.
      </div>

      <div v-else class="anim-rise hidden md:block overflow-x-auto">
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
          <TransitionGroup tag="tbody" name="delivery-row" appear class="divide-y divide-hospital-border/40 text-sm">
            <tr
              v-for="(delivery, index) in deliveries"
              :key="delivery.entrega_id"
              :style="{ '--i': index }"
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
                  v-if="authStore.hasPermission('delivery_index_detail')"
                  type="button"
                  class="delivery-detail-button icon-btn icon-btn-edit p-2 text-hospital-accent bg-hospital-primary border border-hospital-border hover:bg-hospital-accent/10 hover:border-hospital-accent/50 rounded-xl shadow-sm cursor-pointer inline-flex items-center justify-center"
                  @click="openDeliveryDetail(delivery.entrega_id)"
                  :aria-label="`Ver detalle de la entrega ${delivery.entrega_id}`"
                >
                  <i class="bi bi-eye text-sm" aria-hidden="true"></i>
                </button>
              </td>
            </tr>
          </TransitionGroup>
        </table>
      </div>

      <!-- Vista de tarjetas para dispositivos móviles -->
      <TransitionGroup
        v-if="!loading && !error && deliveries.length > 0"
        tag="div"
        name="delivery-card"
        appear
        class="block md:hidden p-4 space-y-3"
      >
        <article
          v-for="(delivery, index) in deliveries"
          :key="delivery.entrega_id"
          :style="{ '--i': index }"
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
              v-if="authStore.hasPermission('delivery_index_detail')"
              type="button"
              class="delivery-detail-button icon-btn icon-btn-edit p-2 text-hospital-accent bg-hospital-primary border border-hospital-border hover:bg-hospital-accent/10 hover:border-hospital-accent/50 rounded-xl shadow-sm cursor-pointer shrink-0"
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
      </TransitionGroup>

      <div v-if="!loading && !error && pagination.total > 0" class="anim-rise" style="--d: 260ms">
        <PaginationComponent
          :current-page="pagination.current_page"
          :total-pages="pagination.pages"
          :per-page="pagination.per_page"
          :total-items="pagination.total"
          :disabled="loading"
          aria-label="Paginación de entregas"
          @page-change="changePage"
          @per-page-change="changePerPage"
        />
      </div>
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
import { storeToRefs } from 'pinia';
import { useDeliveryStore } from '../../stores/deliveryStore';
import DeliveriesFilters from './DeliveriesFilters.vue';
import DeliveryDetailModal from './DeliveryDetailModal.vue';
import PaginationComponent from '../../components/common/PaginationComponent.vue';
import { useAuthStore } from '../../stores/authStore';

const authStore = useAuthStore();
const deliveryStore = useDeliveryStore();
const { deliveries, deliveryMetadata: metadata, deliveryPagination: pagination, deliveriesLoading: loading, deliveriesError: error } = storeToRefs(deliveryStore);
const filters = reactive({
  fecha_desde: '',
  fecha_hasta: '',
  sector_id: '',
  tipo_comida: ''
});

const isDetailModalOpen = ref(false);
const selectedDeliveryId = ref(null);

function loadDeliveries() {
  const params = {
    page: pagination.value.current_page,
    per_page: pagination.value.per_page,
    fecha_desde: filters.fecha_desde || undefined,
    fecha_hasta: filters.fecha_hasta || undefined,
    sector_id: filters.sector_id ? Number(filters.sector_id) : undefined,
    tipo_comida: filters.tipo_comida || undefined
  };

  return deliveryStore.fetchDeliveries(params);
}

function applyFilters() {
  pagination.value.current_page = 1;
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
  pagination.value.current_page = 1;
  loadDeliveries();
}

function changePage(page) {
  pagination.value.current_page = page;
  loadDeliveries();
}

function changePerPage(perPage) {
  pagination.value.per_page = perPage;
  pagination.value.current_page = 1;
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
.anim-rise {
  animation: rise 0.55s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  animation-delay: var(--d, 0ms);
}

@keyframes rise {
  from { opacity: 0; transform: translateY(14px) scale(0.985); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}

.delivery-row-enter-active,
.delivery-card-enter-active {
  animation: delivery-item-in 0.48s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  animation-delay: calc(var(--i, 0) * 45ms);
}

.delivery-row-leave-active,
.delivery-card-leave-active {
  transition: opacity 0.18s ease, transform 0.18s ease;
}

.delivery-row-leave-to,
.delivery-card-leave-to {
  opacity: 0;
  transform: translateY(-6px) scale(0.99);
}

.delivery-row-move,
.delivery-card-move {
  transition: transform 0.3s ease;
}

@keyframes delivery-item-in {
  from { opacity: 0; transform: translateY(12px) scale(0.985); }
  to { opacity: 1; transform: translateY(0) scale(1); }
}

.delivery-detail-button {
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), background-color 0.2s, border-color 0.2s, box-shadow 0.2s;
}

.delivery-detail-button:hover:not(:disabled) {
  transform: translateY(-2px) scale(1.08);
}

.delivery-detail-button:active:not(:disabled) {
  transform: scale(0.88);
}

.delivery-detail-button:hover i {
  animation: eyeBlink 0.8s ease;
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
  .anim-rise,
  .delivery-row-enter-active,
  .delivery-card-enter-active {
    animation: none !important;
  }

  .delivery-row-leave-active,
  .delivery-card-leave-active,
  .delivery-row-move,
  .delivery-card-move {
    transition: none;
  }

  .delivery-detail-button:hover i {
    animation: none;
  }
}
</style>

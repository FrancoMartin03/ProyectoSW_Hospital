<template>
  <div class="space-y-6 p-4 text-hospital-text md:p-6">
    <header class="flex flex-col gap-4 rounded-2xl border border-hospital-border bg-hospital-secondary p-5 shadow-xl sm:flex-row sm:items-center sm:justify-between">
      <div>
        <h1 class="m-0 text-lg font-bold uppercase tracking-wider text-hospital-strong">Comidas autorizadas</h1>
        <p class="m-0 text-[11px] text-hospital-muted">
          Consultá las comidas autorizadas y verificá cuáles ya fueron entregadas.
        </p>
      </div>
      <button
        v-if="canExport"
        type="button"
        class="flex w-full items-center justify-center gap-2 rounded-xl border border-hospital-border bg-hospital-primary px-4 py-2 text-xs font-semibold text-hospital-strong shadow-sm transition-all hover:border-hospital-accent/50 hover:bg-hospital-border/50 active:scale-95 disabled:cursor-not-allowed disabled:opacity-50 sm:w-auto"
        :disabled="exporting || loading || Boolean(dateError)"
        :aria-busy="exporting"
        @click="exportCsv"
      >
        <i class="bi bi-file-earmark-spreadsheet text-hospital-accent" aria-hidden="true"></i>
        {{ exporting ? 'Exportando…' : 'Exportar CSV' }}
      </button>
    </header>

    <div v-if="exportError" class="rounded-xl border border-red-800 bg-red-950/50 p-4 text-sm text-red-200" role="alert">
      {{ exportError }}
    </div>

    <DeliveriesFilters
      :filters="filters"
      :metadata="metadata"
      date-mode="single"
      date-label="Fecha autorización"
      description="Filtrá las comidas autorizadas por fecha, persona, sector o tipo de comida."
      include-person-filters
      @update:filters="updateFilters"
      @filter="applyFilters"
      @reset="resetFilters"
    />

    <section class="overflow-hidden rounded-2xl border border-hospital-border bg-hospital-secondary shadow-xl" aria-label="Solicitudes de comida autorizadas">
      <div class="flex flex-wrap items-center justify-between gap-2 border-b border-hospital-border px-5 py-4">
        <h2 class="m-0 text-base font-bold text-hospital-strong">Solicitudes</h2>
        <span v-if="!loading && !error && !dateError" class="text-sm text-hospital-muted">
          {{ pagination.total }} resultado(s)
        </span>
      </div>

      <div v-if="!canList" class="p-8 text-center text-sm text-red-300" role="alert">
        No tenés permiso para consultar las comidas autorizadas.
      </div>

      <div v-else-if="dateError" class="m-5 rounded-xl border border-red-800 bg-red-950/50 p-4 text-sm text-red-200" role="alert">
        {{ dateError }}
      </div>

      <div v-else-if="loading" class="p-10 text-center text-sm text-hospital-accent" role="status">
        Cargando comidas autorizadas…
      </div>

      <div v-else-if="error" class="m-5 rounded-xl border border-red-800 bg-red-950/50 p-4 text-sm text-red-200" role="alert">
        {{ error }}
        <button
          type="button"
          class="ml-3 underline underline-offset-2 text-hospital-accent hover:text-hospital-accent-hover"
          @click="loadMeals"
        >
          Reintentar
        </button>
      </div>

      <div v-else-if="meals.length === 0" class="p-10 text-center text-sm text-hospital-muted">
        No hay solicitudes autorizadas para los filtros seleccionados.
      </div>

      <div v-else class="hidden overflow-x-auto md:block">
        <table class="w-full border-collapse text-left">
          <thead>
            <tr class="border-b border-hospital-border bg-hospital-primary/80 text-xs uppercase tracking-wider text-hospital-accent">
              <th class="px-5 py-3.5 font-bold">Fecha</th>
              <th class="px-4 py-3.5 font-bold">DNI</th>
              <th class="px-4 py-3.5 font-bold">Nombre y apellido</th>
              <th class="px-4 py-3.5 font-bold">Sector</th>
              <th class="px-4 py-3.5 font-bold">Comida</th>
              <th class="px-4 py-3.5 font-bold">Menú</th>
              <th class="px-4 py-3.5 font-bold">Estado</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-hospital-border/40 text-sm">
            <tr v-for="meal in meals" :key="meal.solicitud_id" class="transition-colors hover:bg-hospital-accent/5">
              <td class="px-4 py-3.5 font-medium text-hospital-strong">{{ meal.fecha }}</td>
              <td class="px-4 py-3.5 font-mono text-hospital-subtle">{{ meal.dni }}</td>
              <td class="px-4 py-3.5 font-medium text-hospital-strong">{{ meal.nombre_apellido }}</td>
              <td class="px-4 py-3.5 text-hospital-subtle">{{ meal.sector }}</td>
              <td class="px-4 py-3.5 text-hospital-subtle">{{ meal.tipo_comida }}</td>
              <td class="px-4 py-3.5 text-hospital-subtle">{{ meal.tipo_menu }}</td>
              <td class="px-4 py-3.5">
                <span
                  class="inline-flex items-center gap-1.5 rounded-full border px-3 py-1 text-xs font-semibold"
                  :class="meal.entregada
                    ? 'border-emerald-500/50 bg-emerald-500/10 text-emerald-400'
                    : 'border-amber-500/50 bg-amber-500/10 text-amber-300'"
                >
                  <i class="bi" :class="meal.entregada ? 'bi-check-circle-fill' : 'bi-hourglass-split'" aria-hidden="true"></i>
                  {{ meal.entregada ? 'Entregada' : 'Pendiente de entrega' }}
                </span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="!loading && !error && !dateError && meals.length > 0" class="space-y-3 p-4 md:hidden">
        <article
          v-for="meal in meals"
          :key="meal.solicitud_id"
          class="space-y-3 rounded-xl border border-hospital-border bg-hospital-primary p-4 shadow-md"
        >
          <div class="flex items-start justify-between gap-3">
            <div class="min-w-0">
              <h3 class="m-0 truncate text-base font-bold text-hospital-strong">{{ meal.nombre_apellido }}</h3>
              <p class="m-0 font-mono text-sm text-hospital-subtle">DNI {{ meal.dni }}</p>
            </div>
            <span
              class="inline-flex shrink-0 items-center gap-1 rounded-full border px-2.5 py-1 text-xs font-semibold"
              :class="meal.entregada
                ? 'border-emerald-500/50 bg-emerald-500/10 text-emerald-400'
                : 'border-amber-500/50 bg-amber-500/10 text-amber-300'"
            >
              <i class="bi" :class="meal.entregada ? 'bi-check-circle-fill' : 'bi-hourglass-split'" aria-hidden="true"></i>
              {{ meal.entregada ? 'Entregada' : 'Pendiente' }}
            </span>
          </div>
          <div class="grid grid-cols-2 gap-2 border-t border-hospital-border/60 pt-3 text-sm">
            <div>
              <span class="block text-xs text-hospital-muted">Fecha</span>
              <span class="font-medium text-hospital-strong">{{ meal.fecha }}</span>
            </div>
            <div>
              <span class="block text-xs text-hospital-muted">Sector</span>
              <span class="font-medium text-hospital-strong">{{ meal.sector }}</span>
            </div>
            <div>
              <span class="block text-xs text-hospital-muted">Comida</span>
              <span class="font-medium text-hospital-strong">{{ meal.tipo_comida }}</span>
            </div>
            <div>
              <span class="block text-xs text-hospital-muted">Tipo de menú</span>
              <span class="font-medium text-hospital-strong">{{ meal.tipo_menu }}</span>
            </div>
          </div>
        </article>
      </div>

      <nav
        v-if="!loading && !error && !dateError && pagination.pages > 1"
        class="flex items-center justify-between gap-3 border-t border-hospital-border p-4"
        aria-label="Paginación de comidas autorizadas"
      >
        <button
          type="button"
          class="rounded-lg border border-hospital-border px-3 py-2 text-sm text-hospital-strong hover:border-hospital-accent/50 hover:bg-hospital-border/25 disabled:cursor-not-allowed disabled:opacity-40"
          :disabled="pagination.current_page <= 1"
          @click="changePage(pagination.current_page - 1)"
        >
          Anterior
        </button>
        <span class="text-xs text-hospital-muted">Página {{ pagination.current_page }} de {{ pagination.pages }}</span>
        <button
          type="button"
          class="rounded-lg border border-hospital-border px-3 py-2 text-sm text-hospital-strong hover:border-hospital-accent/50 hover:bg-hospital-border/25 disabled:cursor-not-allowed disabled:opacity-40"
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
import { computed, onMounted, reactive, ref } from 'vue';
import { useAuthStore } from '../../stores/authStore';
import { authorizedMealsService } from '../../services/authorizedMealsService';
import DeliveriesFilters from '../deliveries/DeliveriesFilters.vue';

const authStore = useAuthStore();
const canList = computed(() => authStore.hasPermission('ver_comidas_autorizadas'));
const canExport = computed(() => canList.value && authStore.userRole === 'Servicio de Alimentación');
const requiredDateMessage = 'Se debe especificar obligatoriamente la fecha de autorizacion';

function todayAsISODate() {
  const now = new Date();
  const localDate = new Date(now.getTime() - now.getTimezoneOffset() * 60000);
  return localDate.toISOString().slice(0, 10);
}

const filters = reactive({
  fecha: todayAsISODate(),
  dni: '',
  nombre_apellido: '',
  sector_id: '',
  tipo_comida: ''
});
const appliedFilters = reactive({ ...filters });
const metadata = reactive({ sectores: [], tipos_comida: [] });
const meals = ref([]);
const loading = ref(false);
const error = ref('');
const dateError = ref('');
const exporting = ref(false);
const exportError = ref('');
let requestSequence = 0;
const pagination = reactive({
  total: 0,
  pages: 1,
  current_page: 1,
  per_page: 25
});

async function loadMeals() {
  if (!canList.value) return;

  if (!appliedFilters.fecha) {
    requestSequence += 1;
    loading.value = false;
    dateError.value = requiredDateMessage;
    meals.value = [];
    return;
  }

  const requestId = ++requestSequence;
  loading.value = true;
  error.value = '';
  dateError.value = '';
  const params = {
    page: pagination.current_page,
    per_page: pagination.per_page,
    fecha: appliedFilters.fecha || undefined,
    dni: appliedFilters.dni || undefined,
    nombre_apellido: appliedFilters.nombre_apellido || undefined,
    sector_id: appliedFilters.sector_id || undefined,
    tipo_comida: appliedFilters.tipo_comida || undefined
  };

  try {
    const result = await authorizedMealsService.getAuthorizedMeals(params);
    if (requestId !== requestSequence) return;

    meals.value = result.comidas || [];
    metadata.sectores = result.sectores || [];
    metadata.tipos_comida = result.tipos_comida || [];
    pagination.total = result.pagination.total;
    pagination.pages = result.pagination.pages;
    pagination.current_page = result.pagination.current_page;
    pagination.per_page = result.pagination.per_page;
  } catch (requestError) {
    if (requestId !== requestSequence) return;

    meals.value = [];
    error.value = requestError.response?.data?.error || 'No se pudieron cargar las comidas autorizadas.';
  } finally {
    if (requestId === requestSequence) loading.value = false;
  }
}

function updateFilters(updatedFilters) {
  Object.assign(filters, updatedFilters);
}

function applyFilters() {
  pagination.current_page = 1;
  if (!filters.fecha) {
    requestSequence += 1;
    loading.value = false;
    dateError.value = requiredDateMessage;
    return;
  }

  Object.assign(appliedFilters, filters);
  dateError.value = '';
  loadMeals();
}

function resetFilters() {
  filters.fecha = todayAsISODate();
  filters.dni = '';
  filters.nombre_apellido = '';
  filters.sector_id = '';
  filters.tipo_comida = '';
}

function changePage(page) {
  pagination.current_page = page;
  loadMeals();
}

async function exportCsv() {
  if (!canExport.value || exporting.value || loading.value || dateError.value) return;

  exporting.value = true;
  exportError.value = '';
  try {
    await authorizedMealsService.downloadAuthorizedMealsCsv({
      fecha: appliedFilters.fecha,
      dni: appliedFilters.dni || undefined,
      nombre_apellido: appliedFilters.nombre_apellido || undefined,
      sector_id: appliedFilters.sector_id || undefined,
      tipo_comida: appliedFilters.tipo_comida || undefined
    });
  } catch (requestError) {
    exportError.value = requestError.message || 'No se pudo exportar el archivo CSV.';
  } finally {
    exporting.value = false;
  }
}

onMounted(loadMeals);
</script>
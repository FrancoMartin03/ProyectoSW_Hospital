<template>
  <div class="space-y-6 p-4 text-hospital-text md:p-6">
    <header class="flex flex-col gap-4 rounded-2xl border border-hospital-border bg-hospital-secondary p-5 shadow-xl sm:flex-row sm:items-center sm:justify-between">
      <div>
        <h1 class="m-0 text-lg font-bold uppercase tracking-wider text-hospital-strong">Solicitudes de comida autorizadas</h1>
        <p class="m-0 text-[11px] text-hospital-muted">
          Consultá las soliciudes de comida autorizadas y verificá cuáles ya fueron entregadas.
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
      description="Filtrá las solicitudes autorizadas por fecha, persona, sector o tipo de comida."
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
        No tenés permiso para consultar las solicitudes de comida autorizadas.
      </div>

      <div v-else-if="dateError" class="m-5 rounded-xl border border-red-800 bg-red-950/50 p-4 text-sm text-red-200" role="alert">
        {{ dateError }}
      </div>

      <div v-else-if="loading" class="p-10 text-center text-sm text-hospital-accent" role="status">
        Cargando solcitudes autorizadas…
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
              <td class="px-4 py-3.5 font-mono text-hospital-subtle">
                <button
                  v-if="canViewPersonMeals"
                  type="button"
                  class="font-mono font-semibold cursor-pointer text-hospital-accent underline underline-offset-2 hover:text-hospital-accent-hover"
                  :aria-label="`Ver solicitudes de ${meal.nombre_apellido}`"
                  @click="openPersonMeals(meal)"
                >
                  {{ meal.dni }}
                </button>
                <span v-else>{{ meal.dni }}</span>
              </td>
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
              <button
                v-if="canViewPersonMeals"
                type="button"
                class="m-0 block font-mono text-sm text-hospital-accent underline underline-offset-2 hover:text-hospital-accent-hover"
                :aria-label="`Ver solicitudes de ${meal.nombre_apellido}`"
                @click="openPersonMeals(meal)"
              >
                DNI {{ meal.dni }}
              </button>
              <p v-else class="m-0 font-mono text-sm text-hospital-subtle">DNI {{ meal.dni }}</p>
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
        aria-label="Paginación de solicitudes autorizadas"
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

    <AuthMealsById
      :is-open="Boolean(selectedPerson)"
      :dni="selectedPerson?.dni || ''"
      :initial-date="selectedPerson?.fecha || ''"
      @close="selectedPerson = null"
    />
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue';
import { storeToRefs } from 'pinia';
import { useAuthStore } from '../../stores/authStore';
import { useAuthorizedMealsStore } from '../../stores/authorizedMealsStore';
import DeliveriesFilters from '../deliveries/DeliveriesFilters.vue';
import AuthMealsById from './AuthMealsById.vue';

const authStore = useAuthStore();
const authorizedMealsStore = useAuthorizedMealsStore();
const {
  meals,
  metadata,
  pagination,
  loading,
  error,
  exporting,
  exportError
} = storeToRefs(authorizedMealsStore);
const canList = computed(() => authStore.hasPermission('ver_comidas_autorizadas'));
const canExport = computed(() => canList.value && authStore.userRole === 'Servicio de Alimentación');
const canViewPersonMeals = computed(() => authStore.hasPermission('ver_comidas_autorizadas_persona'));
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
// 
const appliedFilters = reactive({ ...filters });
const dateError = ref('');
const selectedPerson = ref(null);

function loadMeals() {
  if (!canList.value) return;

  // La fecha es obligatoria para limitar traer todos los elementos al listado.
  if (!appliedFilters.fecha) {
    authorizedMealsStore.cancelAuthorizedMealsRequest();
    dateError.value = requiredDateMessage;
    meals.value = [];
    return;
  }

  dateError.value = '';
  const params = {
    page: pagination.value.current_page,
    per_page: pagination.value.per_page,
    fecha: appliedFilters.fecha || undefined,
    dni: appliedFilters.dni || undefined,
    nombre_apellido: appliedFilters.nombre_apellido || undefined,
    sector_id: appliedFilters.sector_id || undefined,
    tipo_comida: appliedFilters.tipo_comida || undefined
  };

  return authorizedMealsStore.fetchAuthorizedMeals(params);
}

function updateFilters(updatedFilters) {
  Object.assign(filters, updatedFilters);
}

function applyFilters() {
  pagination.value.current_page = 1;
  if (!filters.fecha) {
    authorizedMealsStore.cancelAuthorizedMealsRequest();
    dateError.value = requiredDateMessage;
    return;
  }

  Object.assign(appliedFilters, filters);
  dateError.value = '';
  loadMeals();
}

function resetFilters() {
  // Restablece el formulario sin consultar; la nueva búsqueda requiere pulsar 'Aplicar filtros'.
  filters.fecha = todayAsISODate();
  filters.dni = '';
  filters.nombre_apellido = '';
  filters.sector_id = '';
  filters.tipo_comida = '';
}

function changePage(page) {
  pagination.value.current_page = page;
  loadMeals();
}

function openPersonMeals(meal) {
  if (!canViewPersonMeals.value) return;
  selectedPerson.value = { dni: meal.dni, fecha: meal.fecha };
}

function exportCsv() {
  if (!canExport.value || exporting.value || loading.value || dateError.value) return;

  // La exportación utiliza los mismos filtros que generaron el listado actualmente visible.
  return authorizedMealsStore.exportAuthorizedMealsCsv({
    fecha: appliedFilters.fecha,
    dni: appliedFilters.dni || undefined,
    nombre_apellido: appliedFilters.nombre_apellido || undefined,
    sector_id: appliedFilters.sector_id || undefined,
    tipo_comida: appliedFilters.tipo_comida || undefined
  });
}

onMounted(() => {
  // Evita reutilizar una página anterior con filtros locales recién inicializados.
  pagination.value.current_page = 1;
  loadMeals();
});
</script>
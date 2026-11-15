<template>
  <Teleport to="body">
    <Transition name="modal-fade">
      <div
        v-if="isOpen"
        class="fixed inset-0 z-50 flex items-center justify-center overflow-y-auto p-3 modal-overlay backdrop-blur-md sm:p-5"
        @click.self="close"
      >
        <section
          class="person-meals-panel my-4 w-full max-w-3xl overflow-hidden rounded-3xl border border-hospital-border bg-hospital-secondary text-hospital-text shadow-2xl"
          role="dialog"
          aria-modal="true"
          aria-labelledby="person-meals-title"
        >
          <header class="flex items-center justify-between gap-4 border-b border-hospital-border bg-hospital-bar px-5 py-4 sm:px-7">
            <div class="flex min-w-0 items-center gap-3">
              <div class="flex h-10 w-10 shrink-0 items-center justify-center rounded-2xl border border-hospital-border bg-hospital-soft text-hospital-accent shadow-inner">
                <i class="bi bi-person-lines-fill text-lg" aria-hidden="true"></i>
              </div>
              <div class="min-w-0">
                <h2 id="person-meals-title" class="m-0 truncate text-lg font-bold tracking-tight text-hospital-strong">
                  Solicitudes de {{ person?.nombre_completo || 'persona' }}
                </h2>
                <p class="m-0 font-mono text-xs text-hospital-subtle">DNI {{ dni }}</p>
              </div>
            </div>
            <button
              type="button"
              class="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border border-hospital-border bg-hospital-primary text-hospital-muted transition-colors hover:border-hospital-accent hover:text-hospital-strong"
              aria-label="Cerrar detalle de solicitudes autorizadas"
              @click="close"
            >
              <i class="bi bi-x-lg" aria-hidden="true"></i>
            </button>
          </header>

          <div class="max-h-[calc(100dvh-10rem)] space-y-5 overflow-y-auto p-4 sm:p-6">
            <div class="flex flex-col gap-3 rounded-2xl border border-hospital-border bg-hospital-primary p-4 sm:flex-row sm:items-end">
              <div class="w-full space-y-1.5 sm:max-w-xs">
                <label for="person-meals-date" class="flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-hospital-subtle">
                  <i class="bi bi-calendar-event text-hospital-accent" aria-hidden="true"></i>
                  Fecha del pedido
                </label>
                <input
                  id="person-meals-date"
                  v-model="selectedDate"
                  type="date"
                  required
                  class="w-full rounded-xl border border-hospital-border bg-hospital-secondary px-3.5 py-2.5 text-xs text-hospital-strong shadow-inner transition-all hover:border-hospital-accent/40 focus:border-hospital-accent focus:outline-none focus:ring-2 focus:ring-hospital-accent/20"
                  @change="loadPersonMeals"
                >
              </div>
              <button
                type="button"
                class="inline-flex items-center justify-center gap-2 rounded-xl border border-hospital-border bg-hospital-secondary px-4 py-2.5 text-xs font-semibold text-hospital-strong transition-all hover:border-hospital-accent/50 hover:bg-hospital-border/40 active:scale-95 disabled:cursor-not-allowed disabled:opacity-50"
                :disabled="loading"
                @click="loadToday"
              >
                <i class="bi bi-calendar-check text-hospital-accent" aria-hidden="true"></i>
                Hoy
              </button>
            </div>

            <div v-if="loading" class="rounded-2xl border border-hospital-border bg-hospital-primary p-10 text-center text-sm text-hospital-accent" role="status">
              Cargando solicitudes...
            </div>

            <div v-else-if="error" class="rounded-xl border border-red-800 bg-red-950/50 p-4 text-sm text-red-200" role="alert">
              <p class="m-0">{{ error }}</p>
              <button
                type="button"
                class="mt-3 underline underline-offset-2 text-hospital-accent hover:text-hospital-accent-hover"
                @click="loadPersonMeals"
              >
                Reintentar
              </button>
            </div>

            <section v-else-if="person" class="overflow-hidden rounded-2xl border border-hospital-border bg-hospital-primary">
              <div class="border-b border-hospital-border px-5 py-4">
                <h3 class="m-0 text-sm font-bold text-hospital-strong">
                  Comidas del {{ responseDate || selectedDate }}
                </h3>
              </div>

              <div v-if="meals.length === 0" class="p-8 text-center text-sm text-hospital-muted">
                No hay solicitudes de comida autorizadas para esta persona en la fecha seleccionada.
              </div>

              <div v-else class="overflow-x-auto">
                <table class="w-full min-w-[34rem] border-collapse text-left">
                  <thead>
                    <tr class="border-b border-hospital-border bg-hospital-secondary/70 text-xs uppercase tracking-wider text-hospital-accent">
                      <th class="px-5 py-3.5 font-bold">Tipo de comida</th>
                      <th class="px-4 py-3.5 font-bold">Tipo de menú</th>
                      <th class="px-4 py-3.5 font-bold">Estado de entrega</th>
                    </tr>
                  </thead>
                  <tbody class="divide-y divide-hospital-border/40 text-sm">
                    <tr v-for="meal in meals" :key="meal.solicitud_id" class="transition-colors hover:bg-hospital-accent/5">
                      <td class="px-4 py-3.5 font-medium text-hospital-strong">{{ meal.tipo_comida }}</td>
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
            </section>
          </div>

          <footer class="flex justify-end border-t border-hospital-border bg-hospital-bar px-5 py-4 sm:px-7">
            <button
              type="button"
              class="rounded-xl bg-hospital-accent px-6 py-2.5 text-sm font-bold text-hospital-on-accent transition-colors hover:bg-hospital-accent-hover"
              @click="close"
            >
              Cerrar
            </button>
          </footer>
        </section>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref, watch } from 'vue';
import { authorizedMealsService } from '../../services/authorizedMealsService';

const props = defineProps({
  isOpen: { type: Boolean, default: false },
  dni: { type: String, default: '' },
  initialDate: { type: String, default: '' }
});

const emit = defineEmits(['close']);
const selectedDate = ref(props.initialDate || todayAsISODate());
const person = ref(null);
const meals = ref([]);
const responseDate = ref('');
const loading = ref(false);
const error = ref('');
let requestVersion = 0;

function todayAsISODate() {
  const now = new Date();
  const localDate = new Date(now.getTime() - now.getTimezoneOffset() * 60000);
  return localDate.toISOString().slice(0, 10);
}

async function loadPersonMeals() {
  if (!props.dni) return;

  if (!selectedDate.value) {
    requestVersion += 1;
    loading.value = false;
    person.value = null;
    meals.value = [];
    error.value = 'Seleccioná una fecha para consultar las solicitudes.';
    return;
  }

  // Descarta respuestas que llegan después de cambiar la fecha, la persona o cerrar el modal.
  const currentRequest = ++requestVersion;
  loading.value = true;
  error.value = '';
  person.value = null;
  meals.value = [];

  try {
    const result = await authorizedMealsService.getByPerson(props.dni, { fecha: selectedDate.value });
    if (currentRequest !== requestVersion) return;

    person.value = result.persona;
    responseDate.value = result.fecha;
    meals.value = result.comidas || [];
  } catch (requestError) {
    if (currentRequest === requestVersion) {
      error.value = requestError.response?.data?.error || 'No se pudieron cargar las solicitudes de esta persona.';
    }
  } finally {
    if (currentRequest === requestVersion) loading.value = false;
  }
}

function loadToday() {
  selectedDate.value = todayAsISODate();
  loadPersonMeals();
}

function close() {
  emit('close');
}

function onKeydown(event) {
  if (event.key === 'Escape' && props.isOpen) close();
}

watch(
  () => [props.isOpen, props.dni, props.initialDate],
  ([isOpen, , initialDate]) => {
    if (!isOpen) {
      // Una respuesta pendiente no debe actualizar el estado del modal si se cierra antes.
      requestVersion += 1;
      return;
    }

    selectedDate.value = initialDate || todayAsISODate();
    responseDate.value = '';
    loadPersonMeals();
  },
  { immediate: true }
);

onMounted(() => window.addEventListener('keydown', onKeydown));
onBeforeUnmount(() => {
  requestVersion += 1;
  window.removeEventListener('keydown', onKeydown);
});
</script>

<style scoped>
.modal-overlay {
  background: var(--overlay);
}

.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.25s ease;
}

.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}

.modal-fade-enter-active .person-meals-panel {
  transition: transform 0.3s ease, opacity 0.25s ease;
}

.modal-fade-leave-active .person-meals-panel {
  transition: transform 0.2s ease, opacity 0.15s ease;
}

.modal-fade-enter-from .person-meals-panel,
.modal-fade-leave-to .person-meals-panel {
  transform: translateY(12px) scale(0.98);
  opacity: 0;
}
</style>
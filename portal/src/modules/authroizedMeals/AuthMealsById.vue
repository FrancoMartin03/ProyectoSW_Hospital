<template>
  <RegisterDeliveriesModal
    :open="isOpen"
    :title="`Solicitudes de ${person?.nombre_completo || 'persona'}`"
    :description="`DNI ${dni}`"
    icon="bi-person-lines-fill"
    size="xl"
    :busy="loading"
    body-class="p-0"
    @close="close"
  >
    <div class="space-y-5 p-4 sm:p-6">
      <div class="flex flex-col gap-3 rounded-2xl border border-hospital-border bg-hospital-primary p-4 sm:flex-row sm:items-end">
        <div class="w-full space-y-1.5 sm:max-w-xs">
          <label for="person-meals-date" class="flex items-center gap-1.5 text-sm font-bold uppercase tracking-wider text-hospital-subtle">
            <i class="bi bi-calendar-event text-hospital-accent" aria-hidden="true"></i>
            Fecha del pedido
          </label>
          <input
            id="person-meals-date"
            v-model="selectedDate"
            type="date"
            required
            class="min-h-14 w-full rounded-xl border border-hospital-border bg-hospital-secondary px-4 text-base text-hospital-strong shadow-inner transition-all hover:border-hospital-accent/40 focus:border-hospital-accent focus:outline-none focus:ring-2 focus:ring-hospital-accent/20"
            @change="loadPersonMeals"
          >
        </div>
        <button
          type="button"
          class="min-h-14 min-w-14 inline-flex cursor-pointer items-center justify-center gap-2 rounded-xl border border-hospital-border bg-hospital-secondary px-5 text-base font-semibold text-hospital-strong transition-all hover:border-hospital-accent/50 hover:bg-hospital-border/40 active:scale-95 disabled:cursor-not-allowed disabled:opacity-50"
          :disabled="loading"
          @click="loadToday"
        >
          <i class="bi bi-calendar-check text-lg text-hospital-accent" aria-hidden="true"></i>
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
                      ? 'inline-block px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-950/80 light:bg-emerald-100 text-emerald-400 light:text-emerald-700 border border-emerald-800 light:border-emerald-300 shadow-sm'
                      : 'inline-block px-2.5 py-0.5 rounded-full text-xs font-semibold bg-amber-950/80 light:bg-amber-100 text-amber-400 light:text-amber-700 border border-amber-700 light:border-amber-300 shadow-sm'"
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
  </RegisterDeliveriesModal>
</template>

<script setup>
import { onBeforeUnmount, onMounted, ref, watch } from 'vue';
import { authorizedMealsService } from '../../services/authorizedMealsService';
import RegisterDeliveriesModal from '../deliveries/RegisterDeliveriesModal.vue';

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
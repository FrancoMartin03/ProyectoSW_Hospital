<template>
  <!-- Muestra los filtros; la vista se encarga de consultar los cupos. -->
  <form
    class="bg-hospital-secondary border border-hospital-border rounded-2xl p-4 sm:p-5 grid grid-cols-1 sm:grid-cols-2 lg:flex lg:flex-wrap lg:items-end gap-3.5 sm:gap-4"
    @submit.prevent="emit('filter')"
  >
    <div v-if="showSector" class="w-full lg:flex-1 lg:min-w-48">
      <label for="quota-sector" class="block text-sm font-medium mb-2">Sector</label>
      <select
        id="quota-sector"
        :value="filters.sector_id"
        @change="actualizarCampo('sector_id', $event.target.value)"
        :disabled="loading || loadingSectors"
        class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong rounded-xl px-3 py-2 cursor-pointer transition-colors hover:border-hospital-accent/50 disabled:opacity-50"
      >
        <option value="">Todos los sectores</option>
        <option v-for="sector in sectors" :key="sector.sector_id" :value="sector.sector_id">
          {{ sector.nombre }}
        </option>
      </select>
    </div>

    <div class="w-full lg:flex-1 lg:min-w-40">
      <label for="quota-meal" class="block text-sm font-medium mb-2">Comida</label>
      <select
        id="quota-meal"
        :value="filters.tipo_comida"
        @change="actualizarCampo('tipo_comida', $event.target.value)"
        :disabled="loading"
        class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong rounded-xl px-3 py-2 cursor-pointer transition-colors hover:border-hospital-accent/50 disabled:opacity-50"
      >
        <option value="">Todas las comidas</option>
        <option v-for="comida in meals" :key="comida" :value="comida">{{ comida }}</option>
      </select>
    </div>

    <div class="w-full sm:col-span-2 lg:col-span-1 lg:w-auto lg:min-w-40">
      <label for="quota-sort" class="block text-sm font-medium mb-2">Orden por sector</label>
      <select
        id="quota-sort"
        :value="filters.sort"
        @change="actualizarCampo('sort', $event.target.value)"
        :disabled="loading"
        class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong rounded-xl px-3 py-2 cursor-pointer transition-colors hover:border-hospital-accent/50 disabled:opacity-50"
      >
        <option value="asc">A a Z</option>
        <option value="desc">Z a A</option>
      </select>
    </div>

    <div class="w-full sm:col-span-2 lg:col-span-1 lg:w-auto flex flex-col sm:flex-row gap-2.5 sm:gap-3">
      <button
        type="submit"
        :disabled="loading"
        class="btn-fx btn-shine relative overflow-hidden w-full sm:w-auto px-4 py-2 rounded-xl bg-hospital-accent text-hospital-on-accent font-semibold cursor-pointer hover:bg-hospital-accent-hover shadow-md hover:shadow-hospital-accent/25 active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed"
      >
        Filtrar
      </button>
      <button
        type="button"
        :disabled="loading"
        @click="emit('reset')"
        class="btn-fx btn-shine relative overflow-hidden w-full sm:w-auto px-4 py-2 rounded-xl border border-hospital-border text-hospital-subtle bg-hospital-primary/60 hover:bg-hospital-soft hover:text-hospital-strong hover:border-hospital-accent/40 cursor-pointer active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed"
      >
        Limpiar
      </button>
    </div>
  </form>
</template>

<script setup>
import { nextTick } from 'vue';

// La vista le pasa los valores actuales y las opciones disponibles mediante props.
const props = defineProps({
  filters: { type: Object, required: true },
  sectors: { type: Array, default: () => [] },
  meals: { type: Array, required: true },
  showSector: Boolean,
  loading: Boolean,
  loadingSectors: Boolean,
});

// Como en sectores: avisa que cambiaron los valores, que se aplican o que se limpian.
const emit = defineEmits(['update:filters', 'filter', 'reset']);

async function actualizarCampo(campo, valor) {
  // Envía una copia a la vista en lugar de modificar directamente sus props.
  emit('update:filters', { ...props.filters, [campo]: valor });
  await nextTick();
  emit('filter');
}
</script>

<style scoped>
.btn-fx {
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s, background-color 0.2s, border-color 0.2s, color 0.2s;
}
.btn-fx:hover:not(:disabled) { transform: translateY(-2px); }
.btn-fx:active:not(:disabled) { transform: translateY(0) scale(0.95); }

.btn-shine::before {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(120deg, transparent 25%, rgba(255, 255, 255, 0.45) 50%, transparent 75%);
  transform: translateX(-140%);
  transition: transform 0.65s ease;
  pointer-events: none;
}
.btn-shine:hover:not(:disabled)::before { transform: translateX(140%); }

@media (prefers-reduced-motion: reduce) {
  .btn-fx, .btn-shine::before {
    transition: none !important;
    transform: none !important;
  }
  .btn-shine::before { display: none; }
}
</style>
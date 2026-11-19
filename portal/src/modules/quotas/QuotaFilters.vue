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
        class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong rounded-xl px-3 py-2"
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
        class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong rounded-xl px-3 py-2"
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
        class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong rounded-xl px-3 py-2"
      >
        <option value="asc">A a Z</option>
        <option value="desc">Z a A</option>
      </select>
    </div>

    <div class="w-full sm:col-span-2 lg:col-span-1 lg:w-auto flex flex-col sm:flex-row gap-2.5 sm:gap-3">
      <button
        type="submit"
        :disabled="loading"
        class="w-full sm:w-auto px-4 py-2 rounded-xl bg-hospital-accent text-hospital-on-accent font-semibold disabled:opacity-50"
      >
        Filtrar
      </button>
      <button
        type="button"
        :disabled="loading"
        @click="emit('reset')"
        class="w-full sm:w-auto px-4 py-2 rounded-xl border border-hospital-border text-hospital-subtle disabled:opacity-50"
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
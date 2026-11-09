<template>
  <section class="bg-hospital-secondary border border-hospital-border rounded-3xl shadow-xl overflow-hidden transition-all duration-300 hover:border-hospital-accent/30">
    
    <!--Header para panel de filtros de entregas-->
    <button
      type="button"
      class="w-full bg-hospital-bar border-0 border-b border-hospital-border py-4 px-6 flex justify-between items-center text-left cursor-pointer select-none hover:bg-hospital-border/25 transition-colors"
      :aria-expanded="isOpen"
      aria-controls="delivery-filters-panel"
      @click="isOpen = !isOpen"
    >
      <span class="flex items-center gap-3">
        <span class="w-8 h-8 rounded-xl bg-hospital-soft border border-hospital-border text-hospital-accent flex items-center justify-center shadow-inner">
          <i class="bi bi-funnel-fill text-sm" aria-hidden="true"></i>
        </span>
        <span>
          <h4 class="block text-xs font-bold uppercase tracking-wider text-hospital-strong">Panel de Filtros y Búsqueda</h4>
          <p class="block text-[11px] text-hospital-muted">Filtrá las entregas por fecha, sector o tipo de comida</p>
        </span>
      </span>
      <span class="w-8 h-8 rounded-xl bg-hospital-primary border border-hospital-border text-hospital-muted hover:text-hospital-strong hover:border-hospital-accent transition-all flex items-center justify-center">
        <i
          class="bi bi-chevron-down transform transition-transform duration-300"
          :class="{ 'rotate-180': !isOpen }"
          aria-hidden="true"
        ></i>
      </span>
    </button>

    <!--Contenido del panel-->
    <div id="delivery-filters-panel" v-show="isOpen" class="p-6 transition-all duration-300 space-y-5">
      <div class="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
      <div class="space-y-1.5">
        <label for="delivery-date-from" class="flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-hospital-subtle">
          <i class="bi bi-calendar-event text-hospital-accent" aria-hidden="true"></i> Desde
        </label>
        <input
          id="delivery-date-from"
          type="date"
          :value="filters.fecha_desde"
          class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all shadow-inner"
          @input="updateFilter('fecha_desde', $event.target.value)"
        >
      </div>

      <div class="space-y-1.5">
        <label for="delivery-date-to" class="flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-hospital-subtle">
          <i class="bi bi-calendar-check text-hospital-accent" aria-hidden="true"></i> Hasta
        </label>
        <input
          id="delivery-date-to"
          type="date"
          :value="filters.fecha_hasta"
          class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all shadow-inner"
          @input="updateFilter('fecha_hasta', $event.target.value)"
        >
      </div>

      <div class="space-y-1.5">
        <label for="delivery-sector" class="flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-hospital-subtle">
          <i class="bi bi-hospital text-hospital-accent" aria-hidden="true"></i> Sector
        </label>
        <select
          id="delivery-sector"
          :value="filters.sector_id"
          class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all shadow-inner cursor-pointer"
          @change="updateFilter('sector_id', $event.target.value)"
        >
          <option value="">Todos los sectores</option>
          <option
            v-for="sector in metadata.sectores"
            :key="sector.sector_id"
            :value="sector.sector_id"
          >
            {{ sector.nombre }}
          </option>
        </select>
      </div>

      <div class="space-y-1.5">
        <label for="delivery-meal-type" class="flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-hospital-subtle">
          <i class="bi bi-cup-hot text-hospital-accent" aria-hidden="true"></i> Tipo de comida
        </label>
        <select
          id="delivery-meal-type"
          :value="filters.tipo_comida"
          class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all shadow-inner cursor-pointer"
          @change="updateFilter('tipo_comida', $event.target.value)"
        >
          <option value="">Todos los tipos</option>
          <option v-for="mealType in metadata.tipos_comida" :key="mealType" :value="mealType">
            {{ mealType }}
          </option>
        </select>
      </div>
    </div>

      <div class="flex flex-col-reverse sm:flex-row justify-end items-center gap-3 pt-4 border-t border-hospital-border/50">
      <button
        type="button"
        class="px-5 py-2.5 text-xs font-semibold text-hospital-subtle bg-hospital-primary border border-hospital-border rounded-xl hover:bg-hospital-border/25 hover:border-hospital-accent/40 transition-colors"
        @click="$emit('reset')"
      >
        Limpiar filtros
      </button>
      <button
        type="button"
        class="px-6 py-2.5 text-xs font-bold text-hospital-on-accent bg-hospital-accent rounded-xl hover:bg-hospital-accent-hover transition-colors"
        @click="$emit('filter')"
      >
        <i class="bi bi-search mr-2" aria-hidden="true"></i>
        Aplicar filtros
      </button>
      </div>
    </div>
  </section>
</template>

<script setup>
import { ref } from 'vue';

const props = defineProps({
  filters: { type: Object, required: true },
  metadata: { type: Object, required: true }
});


const emit = defineEmits(['update:filters', 'filter', 'reset']);

const isOpen = ref(true);

//Funcion para actualizar los filtros
function updateFilter(key, value) {
  emit('update:filters', { ...props.filters, [key]: value });
}
</script>

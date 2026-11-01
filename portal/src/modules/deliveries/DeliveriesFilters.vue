<template>
  <section class="bg-[#0d3330] border border-[#164e4b] rounded-3xl shadow-xl overflow-hidden transition-all duration-300 hover:border-[#3bf4c7]/30">
    
    <!--Header para panel de filtros de entregas-->
    <button
      type="button"
      class="w-full bg-[#071f1d] border-0 border-b border-[#164e4b] py-4 px-6 flex justify-between items-center text-left cursor-pointer select-none"
      :aria-expanded="isOpen"
      aria-controls="delivery-filters-panel"
      @click="isOpen = !isOpen"
    >
      <span class="flex items-center gap-3">
        <span class="w-8 h-8 rounded-xl bg-[#134642] border border-[#164e4b] text-[#3bf4c7] flex items-center justify-center shadow-inner">
          <i class="bi bi-funnel-fill text-sm" aria-hidden="true"></i>
        </span>
        <span>
          <h4 class="block text-xs font-bold uppercase tracking-wider text-white">Panel de Filtros y Búsqueda</h4>
          <p class="block text-[11px] text-gray-400">Filtrá las entregas por fecha, sector o tipo de comida</p>
        </span>
      </span>
      <span class="w-8 h-8 rounded-xl bg-[#051614] border border-[#164e4b] text-gray-400 hover:text-white hover:border-[#3bf4c7] transition-all flex items-center justify-center">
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
        <label for="delivery-date-from" class="flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-gray-300">
          <i class="bi bi-calendar-event text-[#3bf4c7]" aria-hidden="true"></i> Desde
        </label>
        <input
          id="delivery-date-from"
          type="date"
          :value="filters.fecha_desde"
          class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 transition-all shadow-inner"
          @input="updateFilter('fecha_desde', $event.target.value)"
        >
      </div>

      <div class="space-y-1.5">
        <label for="delivery-date-to" class="flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-gray-300">
          <i class="bi bi-calendar-check text-[#3bf4c7]" aria-hidden="true"></i> Hasta
        </label>
        <input
          id="delivery-date-to"
          type="date"
          :value="filters.fecha_hasta"
          class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 transition-all shadow-inner"
          @input="updateFilter('fecha_hasta', $event.target.value)"
        >
      </div>

      <div class="space-y-1.5">
        <label for="delivery-sector" class="flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-gray-300">
          <i class="bi bi-hospital text-[#3bf4c7]" aria-hidden="true"></i> Sector
        </label>
        <select
          id="delivery-sector"
          :value="filters.sector_id"
          class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 transition-all shadow-inner cursor-pointer"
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
        <label for="delivery-meal-type" class="flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-gray-300">
          <i class="bi bi-cup-hot text-[#3bf4c7]" aria-hidden="true"></i> Tipo de comida
        </label>
        <select
          id="delivery-meal-type"
          :value="filters.tipo_comida"
          class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 transition-all shadow-inner cursor-pointer"
          @change="updateFilter('tipo_comida', $event.target.value)"
        >
          <option value="">Todos los tipos</option>
          <option v-for="mealType in metadata.tipos_comida" :key="mealType" :value="mealType">
            {{ mealType }}
          </option>
        </select>
      </div>
    </div>

      <div class="flex flex-col-reverse sm:flex-row justify-end items-center gap-3 pt-4 border-t border-[#164e4b]/50">
      <button
        type="button"
        class="px-5 py-2.5 text-xs font-semibold text-gray-300 bg-[#051614] border border-[#164e4b] rounded-xl hover:bg-[#164e4b]/40 transition-colors"
        @click="$emit('reset')"
      >
        Limpiar filtros
      </button>
      <button
        type="button"
        class="px-6 py-2.5 text-xs font-bold text-[#051614] bg-[#3bf4c7] rounded-xl hover:bg-[#22d3a7] transition-colors"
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

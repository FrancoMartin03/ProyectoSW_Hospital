<!-- src/modules/summaries/SummaryFilters.vue -->
<template>
  <section class="bg-[#0d3330] border border-[#164e4b] rounded-3xl shadow-xl overflow-hidden transition-all duration-300 hover:border-[#3bf4c7]/30">
    
    <!-- Header del Panel de Filtros -->
    <div class="bg-[#071f1d] border-b border-[#164e4b] py-4 px-6 flex justify-between items-center cursor-pointer select-none" @click="isOpen = !isOpen">
      <div class="flex items-center gap-3">
        <div class="w-8 h-8 rounded-xl bg-[#134642] border border-[#164e4b] text-[#3bf4c7] flex items-center justify-center shadow-inner">
          <i class="bi bi-funnel-fill text-sm"></i>
        </div>
        <div>
          <h4 class="text-xs font-bold uppercase tracking-wider text-white m-0">Panel de Filtros y Agrupamiento Analítico</h4>
          <p class="text-[11px] text-gray-400 m-0">Configure el agrupamiento, rangos de fecha y atributos para generar el reporte</p>
        </div>
      </div>
      <button 
        type="button" 
        class="w-8 h-8 rounded-xl bg-[#051614] border border-[#164e4b] text-gray-400 hover:text-white hover:border-[#3bf4c7] transition-all flex items-center justify-center cursor-pointer focus:outline-none"
        :aria-expanded="isOpen"
      >
        <i class="bi bi-chevron-down transform transition-transform duration-300" :class="{ 'rotate-180': !isOpen }"></i>
      </button>
    </div>
    
    <!-- Contenido -->
    <div v-show="isOpen" class="p-6 transition-all duration-300 space-y-5">
      
      <!-- Cuadrícula de Filtros -->
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        
        <!-- Agrupamiento Dinámico -->
        <div class="space-y-1.5">
          <label for="agrupamiento" class="block text-[11px] font-bold uppercase tracking-wider text-gray-300 flex items-center gap-1.5">
            <i class="bi bi-layers-half text-[#3bf4c7]"></i> Agrupar por
          </label>
          <select 
            id="agrupamiento" 
            :value="filters.agrupamiento" 
            @change="$emit('update:filters', { ...filters, agrupamiento: $event.target.value }); $emit('filter')"
            class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 transition-all cursor-pointer shadow-inner"
          >
            <option value="">Sin Agrupar (General)</option>
            <option value="sector">Sector de Entrega</option>
            <option value="tipo_comida">Tipo de Comida</option>
            <option value="tipo_menu">Tipo de Menú</option>
            <option value="dia">Día</option>
            <option value="semana">Semana</option>
            <option value="mes">Mes</option>
            <option value="condicion">Condición</option>
          </select>
        </div>

        <!-- Fecha Desde -->
        <div class="space-y-1.5">
          <label for="fecha_desde" class="block text-[11px] font-bold uppercase tracking-wider text-gray-300 flex items-center gap-1.5">
            <i class="bi bi-calendar-event text-[#3bf4c7]"></i> Fecha Desde
          </label>
          <input 
            type="date" 
            id="fecha_desde" 
            :value="filters.fecha_desde" 
            @input="$emit('update:filters', { ...filters, fecha_desde: $event.target.value }); debouncedFetch()" 
            class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 transition-all shadow-inner [color-scheme:dark]"
          >
        </div>

        <!-- Fecha Hasta -->
        <div class="space-y-1.5">
          <label for="fecha_hasta" class="block text-[11px] font-bold uppercase tracking-wider text-gray-300 flex items-center gap-1.5">
            <i class="bi bi-calendar-check text-[#3bf4c7]"></i> Fecha Hasta
          </label>
          <input 
            type="date" 
            id="fecha_hasta" 
            :value="filters.fecha_hasta" 
            @input="$emit('update:filters', { ...filters, fecha_hasta: $event.target.value }); debouncedFetch()" 
            class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 transition-all shadow-inner [color-scheme:dark]"
          >
        </div>

        <!-- Sector -->
        <div class="space-y-1.5">
          <label for="sector" class="block text-[11px] font-bold uppercase tracking-wider text-gray-300 flex items-center gap-1.5">
            <i class="bi bi-hospital text-[#3bf4c7]"></i> Sector
          </label>
          <select 
            id="sector" 
            :value="filters.sector" 
            @change="$emit('update:filters', { ...filters, sector: $event.target.value }); $emit('filter')"
            class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 transition-all cursor-pointer shadow-inner"
          >
            <option value="">Todos los sectores</option>
            <option v-for="sec in metadata.sectores" :key="sec.id" :value="sec.id">
              {{ sec.nombre }}
            </option>
          </select>
        </div>

        <!-- Tipo de Comida -->
        <div class="space-y-1.5">
          <label for="tipo_comida" class="block text-[11px] font-bold uppercase tracking-wider text-gray-300 flex items-center gap-1.5">
            <i class="bi bi-clock-history text-[#3bf4c7]"></i> Turno / Tipo Comida
          </label>
          <select 
            id="tipo_comida" 
            :value="filters.tipo_comida" 
            @change="$emit('update:filters', { ...filters, tipo_comida: $event.target.value }); $emit('filter')"
            class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 transition-all cursor-pointer shadow-inner"
          >
            <option value="">Todos los turnos</option>
            <option value="Almuerzo">Almuerzo</option>
            <option value="Cena">Cena</option>
          </select>
        </div>

        <!-- Tipo de Menú -->
        <div class="space-y-1.5">
          <label for="tipo_menu" class="block text-[11px] font-bold uppercase tracking-wider text-gray-300 flex items-center gap-1.5">
            <i class="bi bi-cup-hot text-[#3bf4c7]"></i> Tipo de Menú
          </label>
          <select 
            id="tipo_menu" 
            :value="filters.tipo_menu" 
            @change="$emit('update:filters', { ...filters, tipo_menu: $event.target.value }); $emit('filter')"
            class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 transition-all cursor-pointer shadow-inner"
          >
            <option value="">Todos los menús</option>
            <option v-for="tm in metadata.tipos_menu" :key="tm.id" :value="tm.id">
              {{ tm.nombre }}
            </option>
          </select>
        </div>

        <!-- Estado Operativo -->
        <div class="space-y-1.5">
          <label for="estado" class="block text-[11px] font-bold uppercase tracking-wider text-gray-300 flex items-center gap-1.5">
            <i class="bi bi-activity text-[#3bf4c7]"></i> Estado Solicitud
          </label>
          <select 
            id="estado" 
            :value="filters.estado" 
            @change="$emit('update:filters', { ...filters, estado: $event.target.value }); $emit('filter')"
            class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 transition-all cursor-pointer shadow-inner"
          >
            <option value="">Todos los estados</option>
            <option value="PENDIENTE">PENDIENTE</option>
            <option value="AUTORIZADA">AUTORIZADA</option>
            <option value="RECHAZADA">RECHAZADA</option>
            <option value="ENTREGADA">ENTREGADA</option>
          </select>
        </div>

        <!-- Condición -->
        <div class="space-y-1.5">
          <label for="condicion" class="block text-[11px] font-bold uppercase tracking-wider text-gray-300 flex items-center gap-1.5">
            <i class="bi bi-tag text-[#3bf4c7]"></i> Condición
          </label>
          <select 
            id="condicion" 
            :value="filters.condicion" 
            @change="$emit('update:filters', { ...filters, condicion: $event.target.value }); $emit('filter')"
            class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 transition-all cursor-pointer shadow-inner"
          >
            <option value="">Todas las condiciones</option>
            <option value="REGULAR">Regular</option>
            <option value="EXCEPCION">Excepción</option>
            <option value="RESIDENTE">Residente</option>
          </select>
        </div>

      </div>

      <!-- Barra Inferior con Botones de Acción -->
      <div class="flex flex-col sm:flex-row justify-end items-center gap-3 pt-4 border-t border-[#164e4b]/50">
        <button 
          type="button" 
          class="w-full sm:w-auto px-5 py-2.5 text-xs font-semibold text-gray-300 bg-[#051614] border border-[#164e4b] rounded-xl hover:bg-[#164e4b]/40 hover:text-white transition-all cursor-pointer flex items-center justify-center gap-2 active:scale-95" 
          @click="$emit('reset')"
        >
          <i class="bi bi-x-circle text-gray-400"></i> Limpiar Filtros
        </button>
        <button 
          type="button" 
          class="w-full sm:w-auto px-6 py-2.5 text-xs font-bold text-[#051614] bg-[#3bf4c7] rounded-xl hover:bg-[#22d3a7] transition-all cursor-pointer flex items-center justify-center gap-2 shadow-lg shadow-[#3bf4c7]/20 active:scale-95" 
          @click="$emit('filter')"
        >
          <i class="bi bi-search"></i> Consultar Reporte
        </button>
      </div>

    </div>
  </section>
</template>

<script setup>
import { ref } from 'vue';

defineProps({
  filters: { type: Object, required: true },
  metadata: { type: Object, required: true }
});

const emit = defineEmits(['update:filters', 'filter', 'reset', 'debounced-fetch']);

const isOpen = ref(true);

let timeoutId = null;
const debouncedFetch = () => {
  clearTimeout(timeoutId);
  timeoutId = setTimeout(() => {
    emit('debounced-fetch');
  }, 300);
};
</script>
<!-- src/modules/personnel/PersonnelFilters.vue -->
<template>
  <section class="bg-[#0d3330] border border-[#164e4b] rounded-3xl shadow-xl overflow-hidden transition-all duration-300 hover:border-[#3bf4c7]/30">
    
    <!-- Header del Panel de Filtros -->
    <div class="bg-[#071f1d] border-b border-[#164e4b] py-4 px-6 flex justify-between items-center cursor-pointer select-none" @click="isOpen = !isOpen">
      <div class="flex items-center gap-3">
        <div class="w-8 h-8 rounded-xl bg-[#134642] border border-[#164e4b] text-[#3bf4c7] flex items-center justify-center shadow-inner">
          <i class="bi bi-funnel-fill text-sm"></i>
        </div>
        <div>
          <h4 class="text-xs font-bold uppercase tracking-wider text-white m-0">Panel de Filtros y Búsqueda</h4>
          <p class="text-[11px] text-gray-400 m-0">Filtre los registros por DNI, nombre, sector o estado operativo</p>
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
    
    <!-- Contenido  -->
    <div v-show="isOpen" class="p-6 transition-all duration-300 space-y-5">
      
      <!-- Cuadrícula de Filtros -->
      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        
        <!-- DNI -->
        <div class="space-y-1.5">
          <label for="dni" class="block text-[11px] font-bold uppercase tracking-wider text-gray-300 flex items-center gap-1.5">
            <i class="bi bi-card-heading text-[#3bf4c7]"></i> DNI
          </label>
          <input 
            type="text" 
            id="dni" 
            :value="filters.dni" 
            @input="$emit('update:filters', { ...filters, dni: $event.target.value }); debouncedFetch()" 
            placeholder="Ej: 35123456"
            class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 placeholder:text-gray-600 transition-all shadow-inner"
          >
        </div>

        <!-- Nombre / Apellido -->
        <div class="space-y-1.5">
          <label for="nombre" class="block text-[11px] font-bold uppercase tracking-wider text-gray-300 flex items-center gap-1.5">
            <i class="bi bi-person text-[#3bf4c7]"></i> Nombre / Apellido
          </label>
          <input 
            type="text" 
            id="nombre" 
            :value="filters.nombre" 
            @input="$emit('update:filters', { ...filters, nombre: $event.target.value }); debouncedFetch()" 
            placeholder="Ej: Juan Pérez"
            class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 placeholder:text-gray-600 transition-all shadow-inner"
          >
        </div>

        <!-- Tipo de Personal -->
        <div class="space-y-1.5">
          <label for="tipo_id" class="block text-[11px] font-bold uppercase tracking-wider text-gray-300 flex items-center gap-1.5">
            <i class="bi bi-people text-[#3bf4c7]"></i> Tipo Personal
          </label>
          <select 
            id="tipo_id" 
            :value="filters.tipo_id" 
            @change="$emit('update:filters', { ...filters, tipo_id: $event.target.value }); $emit('filter')"
            class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 transition-all cursor-pointer shadow-inner"
          >
            <option value="">Todos los tipos</option>
            <option v-for="tp in metadata.tipos_personal" :key="tp.id" :value="tp.id">{{ tp.nombre }}</option>
          </select>
        </div>

        <!-- Sector -->
        <div class="space-y-1.5">
          <label for="sector_id" class="block text-[11px] font-bold uppercase tracking-wider text-gray-300 flex items-center gap-1.5">
            <i class="bi bi-hospital text-[#3bf4c7]"></i> Sector
          </label>
          <select 
            id="sector_id" 
            :value="filters.sector_id" 
            @change="$emit('update:filters', { ...filters, sector_id: $event.target.value }); $emit('filter')"
            class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 transition-all cursor-pointer shadow-inner"
          >
            <option value="">Todos los sectores</option>
            <option v-for="sec in metadata.sectores" :key="sec.id" :value="sec.id">{{ sec.nombre }}</option>
          </select>
        </div>

        <!-- Tipo de Menú -->
        <div class="space-y-1.5">
          <label for="tipo_menu_id" class="block text-[11px] font-bold uppercase tracking-wider text-gray-300 flex items-center gap-1.5">
            <i class="bi bi-cup-hot text-[#3bf4c7]"></i> Tipo de Menú
          </label>
          <select 
            id="tipo_menu_id" 
            :value="filters.tipo_menu_id" 
            @change="$emit('update:filters', { ...filters, tipo_menu_id: $event.target.value }); $emit('filter')"
            class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 transition-all cursor-pointer shadow-inner"
          >
            <option value="">Todos los menús</option>
            <option v-for="tm in metadata.tipos_menu" :key="tm.id" :value="tm.id">{{ tm.nombre }}</option>
          </select>
        </div>

        <!-- Estado -->
        <div class="space-y-1.5">
          <label for="activo" class="block text-[11px] font-bold uppercase tracking-wider text-gray-300 flex items-center gap-1.5">
            <i class="bi bi-activity text-[#3bf4c7]"></i> Estado
          </label>
          <select 
            id="activo" 
            :value="filters.activo" 
            @change="$emit('update:filters', { ...filters, activo: $event.target.value === 'true' }); $emit('filter')"
            class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 transition-all cursor-pointer shadow-inner"
          >
            <option :value="true">Activos</option>
            <option :value="false">Inactivos</option>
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
          <i class="bi bi-search"></i> Aplicar Filtros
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
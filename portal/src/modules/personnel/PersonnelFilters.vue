<!-- src/modules/personnel/PersonnelFilters.vue -->
<template>
  <section class="bg-hospital-secondary border border-hospital-border rounded-3xl shadow-xl overflow-hidden transition-all duration-300 hover:border-hospital-accent/30 hover:shadow-2xl">
    
    <!-- Header del Panel de Filtros -->
    <div class="hdr bg-hospital-bar border-b border-hospital-border py-4 px-6 flex justify-between items-center cursor-pointer select-none transition-colors duration-200 hover:bg-hospital-border/25" @click="isOpen = !isOpen">
      <div class="flex items-center gap-3">
        <div class="hdr-icon w-8 h-8 rounded-xl bg-hospital-soft border border-hospital-border text-hospital-accent flex items-center justify-center shadow-inner">
          <i class="bi bi-funnel-fill text-sm"></i>
        </div>
        <div>
          <h4 class="text-xs font-bold uppercase tracking-wider text-hospital-strong m-0">Panel de Filtros y Búsqueda</h4>
          <p class="text-[11px] text-hospital-muted m-0">Filtre los registros por DNI, nombre, sector o estado operativo</p>
        </div>
      </div>
      <button 
        type="button" 
        class="chev-btn w-8 h-8 rounded-xl bg-hospital-primary border border-hospital-border text-hospital-muted hover:text-hospital-strong hover:border-hospital-accent transition-all flex items-center justify-center cursor-pointer focus:outline-none"
        :aria-expanded="isOpen"
      >
        <i class="bi bi-chevron-down transform transition-transform duration-500" :class="{ 'rotate-180': !isOpen }"></i>
      </button>
    </div>
    
    <!-- Contenido con animación de despliegue -->
    <div class="collapse-grid" :class="{ 'is-open': isOpen }" :inert="!isOpen ? '' : null">
      <div class="collapse-inner">
        <div class="p-6 space-y-5">
      
          <!-- Cuadrícula de Filtros -->
          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
            
            <!-- DNI -->
            <div class="field filter-item space-y-1.5" style="--i: 0">
              <label for="dni" class="block text-[11px] font-bold uppercase tracking-wider text-hospital-subtle flex items-center gap-1.5">
                <i class="bi bi-card-heading text-hospital-accent"></i> DNI
              </label>
              <input 
                type="text" 
                id="dni" 
                :value="filters.dni" 
                @input="$emit('update:filters', { ...filters, dni: $event.target.value }); debouncedFetch()" 
                placeholder="Ej: 35123456"
                class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 placeholder:text-hospital-muted/50 transition-all shadow-inner"
              >
            </div>

            <!-- Nombre / Apellido -->
            <div class="field filter-item space-y-1.5" style="--i: 1">
              <label for="nombre" class="block text-[11px] font-bold uppercase tracking-wider text-hospital-subtle flex items-center gap-1.5">
                <i class="bi bi-person text-hospital-accent"></i> Nombre / Apellido
              </label>
              <input 
                type="text" 
                id="nombre" 
                :value="filters.nombre" 
                @input="$emit('update:filters', { ...filters, nombre: $event.target.value }); debouncedFetch()" 
                placeholder="Ej: Juan Pérez"
                class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 placeholder:text-hospital-muted/50 transition-all shadow-inner"
              >
            </div>

            <!-- Tipo de Personal -->
            <div class="field filter-item space-y-1.5" style="--i: 2">
              <label for="tipo_id" class="block text-[11px] font-bold uppercase tracking-wider text-hospital-subtle flex items-center gap-1.5">
                <i class="bi bi-people text-hospital-accent"></i> Tipo Personal
              </label>
              <select 
                id="tipo_id" 
                :value="filters.tipo_id" 
                @change="$emit('update:filters', { ...filters, tipo_id: $event.target.value }); $emit('filter')"
                class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all cursor-pointer shadow-inner"
              >
                <option value="">Todos los tipos</option>
                <option v-for="tp in metadata.tipos_personal" :key="tp.id" :value="tp.id">{{ tp.nombre }}</option>
              </select>
            </div>

            <!-- Sector -->
            <div class="field filter-item space-y-1.5" style="--i: 3">
              <label for="sector_id" class="block text-[11px] font-bold uppercase tracking-wider text-hospital-subtle flex items-center gap-1.5">
                <i class="bi bi-hospital text-hospital-accent"></i> Sector
              </label>
              <select 
                id="sector_id" 
                :value="filters.sector_id" 
                @change="$emit('update:filters', { ...filters, sector_id: $event.target.value }); $emit('filter')"
                class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all cursor-pointer shadow-inner"
              >
                <option value="">Todos los sectores</option>
                <option v-for="sec in metadata.sectores" :key="sec.id" :value="sec.id">{{ sec.nombre }}</option>
              </select>
            </div>

            <!-- Tipo de Menú -->
            <div class="field filter-item space-y-1.5" style="--i: 4">
              <label for="tipo_menu_id" class="block text-[11px] font-bold uppercase tracking-wider text-hospital-subtle flex items-center gap-1.5">
                <i class="bi bi-cup-hot text-hospital-accent"></i> Tipo de Menú
              </label>
              <select 
                id="tipo_menu_id" 
                :value="filters.tipo_menu_id" 
                @change="$emit('update:filters', { ...filters, tipo_menu_id: $event.target.value }); $emit('filter')"
                class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all cursor-pointer shadow-inner"
              >
                <option value="">Todos los menús</option>
                <option v-for="tm in metadata.tipos_menu" :key="tm.id" :value="tm.id">{{ tm.nombre }}</option>
              </select>
            </div>

            <!-- Estado -->
            <div class="field filter-item space-y-1.5" style="--i: 5">
              <label for="activo" class="block text-[11px] font-bold uppercase tracking-wider text-hospital-subtle flex items-center gap-1.5">
                <i class="bi bi-activity text-hospital-accent"></i> Estado
              </label>
              <select 
                id="activo" 
                :value="filters.activo" 
                @change="$emit('update:filters', { ...filters, activo: $event.target.value === 'true' }); $emit('filter')"
                class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all cursor-pointer shadow-inner"
              >
                <option :value="true">Activos</option>
                <option :value="false">Inactivos</option>
              </select>
            </div>

          </div>

          <!-- Barra Inferior con Botones de Acción -->
          <div class="filter-item flex flex-col sm:flex-row justify-end items-center gap-3 pt-4 border-t border-hospital-border/50" style="--i: 6">
            <button 

              type="button" 
              class="btn-fx btn-reset w-full sm:w-auto px-5 py-2.5 text-xs font-semibold text-hospital-subtle bg-hospital-primary border border-hospital-border rounded-xl hover:bg-hospital-border/40 hover:text-hospital-strong transition-all cursor-pointer flex items-center justify-center gap-2 active:scale-95" 
              @click="$emit('reset')"
            >
              <i class="bi bi-x-circle text-hospital-muted"></i> Limpiar Filtros
            </button>
            <button 

              type="button" 
              class="btn-fx btn-shine btn-search relative overflow-hidden w-full sm:w-auto px-6 py-2.5 text-xs font-bold text-hospital-on-accent bg-hospital-accent rounded-xl hover:bg-hospital-accent-hover transition-all cursor-pointer flex items-center justify-center gap-2 shadow-lg shadow-hospital-accent/20 hover:shadow-hospital-accent/40 active:scale-95" 
              @click="$emit('filter')"
            >
              <i class="bi bi-search"></i> Aplicar Filtros
            </button>
          </div>

        </div>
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

<style scoped>
/* ---------- Despliegue del panel ---------- */
.collapse-grid {
  display: grid;
  grid-template-rows: 0fr;
  opacity: 0;
  visibility: hidden;
  transition:
    grid-template-rows 0.5s cubic-bezier(0.22, 1, 0.36, 1),
    opacity 0.3s ease,
    visibility 0s linear 0.5s;
}
.collapse-grid.is-open {
  grid-template-rows: 1fr;
  opacity: 1;
  visibility: visible;
  transition:
    grid-template-rows 0.5s cubic-bezier(0.22, 1, 0.36, 1),
    opacity 0.35s ease 0.05s,
    visibility 0s;
}
.collapse-inner {
  overflow: hidden;
  min-height: 0;
}

/* ---------- Entrada escalonada de los filtros ---------- */
.is-open .filter-item {
  animation: itemIn 0.55s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  animation-delay: calc(var(--i, 0) * 60ms + 120ms);
}
@keyframes itemIn {
  from { opacity: 0; transform: translateY(14px); }
  to   { opacity: 1; transform: translateY(0); }
}

/* ---------- Cabecera ---------- */
.hdr-icon { transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1); }
.hdr:hover .hdr-icon { animation: funnelTilt 0.7s ease; }
@keyframes funnelTilt {
  0%, 100% { transform: rotate(0) scale(1); }
  30% { transform: rotate(-16deg) scale(1.15); }
  60% { transform: rotate(12deg) scale(1.1); }
}
.chev-btn:hover { transform: scale(1.1); }
.chev-btn:active { transform: scale(0.9); }

/* ---------- Campos: etiqueta e icono reaccionan al foco ---------- */
.field label { transition: color 0.2s ease, transform 0.2s ease; }
.field label i { display: inline-block; }
.field:focus-within label { color: var(--accent); transform: translateX(2px); }
.field:focus-within label i { animation: iconPop 0.45s cubic-bezier(0.34, 1.56, 0.64, 1); }
@keyframes iconPop {
  0% { transform: scale(1) rotate(0); }
  50% { transform: scale(1.5) rotate(-12deg); }
  100% { transform: scale(1) rotate(0); }
}

/* ---------- Botones ---------- */
.btn-fx {
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s, background-color 0.2s, border-color 0.2s;
}
.btn-fx:hover { transform: translateY(-2px); }
.btn-fx:active { transform: translateY(0) scale(0.95); }
.btn-fx i { display: inline-block; }
.btn-reset:hover i { animation: spinOnce 0.5s ease; }
.btn-search:hover i { animation: searchSwing 0.6s ease; }

.btn-shine::before {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(120deg, transparent 30%, rgba(255, 255, 255, 0.45) 50%, transparent 70%);
  transform: translateX(-130%);
  transition: transform 0.7s ease;
  pointer-events: none;
}
.btn-shine:hover::before { transform: translateX(130%); }

@keyframes spinOnce { to { transform: rotate(180deg) scale(1.1); } }
@keyframes searchSwing {
  0%, 100% { transform: rotate(0) scale(1); }
  30% { transform: rotate(-18deg) scale(1.2); }
  60% { transform: rotate(10deg) scale(1.15); }
}

/* ---------- Accesibilidad ---------- */
@media (prefers-reduced-motion: reduce) {
  .collapse-grid, .collapse-grid.is-open, .btn-fx, .hdr-icon, .field label { transition: none; }
  .is-open .filter-item, .hdr:hover .hdr-icon, .field:focus-within label i,
  .btn-reset:hover i, .btn-search:hover i { animation: none; }
  .btn-fx:hover { transform: none; }
  .btn-shine::before { display: none; }
}
</style>
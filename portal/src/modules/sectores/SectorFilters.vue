<!-- src/modules/sectors/SectorFilters.vue -->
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
          <p class="text-[11px] text-hospital-muted m-0">Filtre los sectores por nombre, jefe de servicio o estado operativo</p>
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
          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            
            <!-- Nombre del Sector -->
            <div class="field filter-item space-y-1.5" style="--i: 0">
              <label for="filter_nombre" class="block text-[11px] font-bold uppercase tracking-wider text-hospital-subtle flex items-center gap-1.5">
                <i class="bi bi-hospital text-hospital-accent"></i> Nombre del Sector
              </label>
              <input 
                type="text" 
                id="filter_nombre" 
                v-model="localNombre"
                @input="handleNombreInput" 
                placeholder="Ej: Quirófano, Guardia..."
                :style="nombreError ? 'border-color: #ef4444 !important;' : ''"
                class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 placeholder:text-hospital-muted/50 transition-all shadow-inner"
              >
              <p 
                v-if="nombreError" 
                style="color: #f87171;" 
                class="text-[11px] font-semibold flex items-center gap-1 pl-1 pt-0.5 m-0"
              >
                <i class="bi bi-exclamation-circle-fill"></i>
                <span>{{ nombreError }}</span>
              </p>
            </div>

            <!-- Jefe de Servicio -->
            <div class="field filter-item space-y-1.5" style="--i: 1">
              <label for="jefe_id" class="block text-[11px] font-bold uppercase tracking-wider text-hospital-subtle flex items-center gap-1.5">
                <i class="bi bi-person-badge text-hospital-accent"></i> Jefe de Servicio
              </label>
              <select 
                id="jefe_id" 
                :value="filters.jefe_id" 
                @change="handleSelectChange('jefe_id', $event.target.value)"
                class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all cursor-pointer shadow-inner"
              >
                <option value="">Todos los Jefes</option>
                <option 
                  v-for="jefe in metadata.jefes_filtro" 
                  :key="jefe.user_id" 
                  :value="jefe.user_id"
                >
                  {{ jefe.nombre_completo }}
                </option>
              </select>
            </div>

            <!-- Estado -->
            <div class="field filter-item space-y-1.5" style="--i: 2">
              <label for="estado" class="block text-[11px] font-bold uppercase tracking-wider text-hospital-subtle flex items-center gap-1.5">
                <i class="bi bi-activity text-hospital-accent"></i> Estado Operativo
              </label>
              <select 
                id="estado" 
                :value="filters.estado" 
                @change="handleSelectChange('estado', $event.target.value)"
                class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all cursor-pointer shadow-inner"
              >
                <option value="activo">Solo Activos</option>
                <option value="inactivo">Solo Inactivos</option>
                <option value="todos">Todos los Estados</option>
              </select>
            </div>

          </div>

          <!-- Barra Inferior con Botón de Acción -->
          <div class="filter-item flex justify-end items-center pt-4 border-t border-hospital-border/50" style="--i: 3">
            <button 
              type="button" 
              class="btn-fx btn-reset w-full sm:w-auto px-5 py-2.5 text-xs font-semibold text-hospital-subtle bg-hospital-primary border border-hospital-border rounded-xl hover:bg-hospital-border/40 hover:text-hospital-strong transition-all cursor-pointer flex items-center justify-center gap-2 active:scale-95" 
              @click="handleReset"
            >
              <i class="bi bi-x-circle text-hospital-muted"></i> Limpiar Filtros
            </button>
          </div>

        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { ref, watch } from 'vue';

const props = defineProps({
  filters: { type: Object, required: true },
  metadata: { type: Object, required: true }
});

const emit = defineEmits(['update:filters', 'filter', 'reset', 'debounced-fetch']);

const isOpen = ref(true);
const localNombre = ref(props.filters.nombre || '');
const nombreError = ref('');

watch(() => props.filters.nombre, (newVal) => {
  if (newVal !== localNombre.value) {
    localNombre.value = newVal || '';
  }
});

const NOMBRE_REGEX = /^[a-zA-ZáéíóúÁÉÍÓÚñÑ0-9\s().]+$/;

const validateNombreFilter = (valor) => {
  const limpio = (valor || '').trim();
  if (!limpio) {
    nombreError.value = '';
    return true;
  }
  if (limpio.length > 100) {
    nombreError.value = 'El nombre no puede superar los 100 caracteres.';
    return false;
  }
  if (!NOMBRE_REGEX.test(limpio)) {
    nombreError.value = 'Solo se permiten letras, números, espacios, puntos y paréntesis.';
    return false;
  }
  nombreError.value = '';
  return true;
};

let timeoutId = null;
const debouncedFetch = () => {
  clearTimeout(timeoutId);
  timeoutId = setTimeout(() => {
    emit('debounced-fetch');
  }, 300);
};

const handleNombreInput = () => {
  const valor = localNombre.value;
  emit('update:filters', { ...props.filters, nombre: valor });
  clearTimeout(timeoutId);

  if (validateNombreFilter(valor)) {
    debouncedFetch();
  }
};

const handleSelectChange = (campo, valor) => {
  emit('update:filters', { ...props.filters, [campo]: valor });
  if (validateNombreFilter(localNombre.value)) {
    emit('filter');
  }
};

const handleReset = () => {
  clearTimeout(timeoutId);
  localNombre.value = '';
  nombreError.value = '';
  emit('reset');
};
</script>

<style scoped>
.collapse-grid {
  display: grid;
  grid-template-rows: 0fr;
  opacity: 0;
  visibility: hidden;
  transition: grid-template-rows 0.5s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.3s ease, visibility 0s linear 0.5s;
}
.collapse-grid.is-open {
  grid-template-rows: 1fr;
  opacity: 1;
  visibility: visible;
  transition: grid-template-rows 0.5s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.35s ease 0.05s, visibility 0s;
}
.collapse-inner { overflow: hidden; min-height: 0; }

.is-open .filter-item {
  animation: itemIn 0.55s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  animation-delay: calc(var(--i, 0) * 60ms + 120ms);
}
@keyframes itemIn {
  from { opacity: 0; transform: translateY(14px); }
  to   { opacity: 1; transform: translateY(0); }
}

.hdr-icon { transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1); }
.hdr:hover .hdr-icon { animation: funnelTilt 0.7s ease; }
@keyframes funnelTilt {
  0%, 100% { transform: rotate(0) scale(1); }
  30% { transform: rotate(-16deg) scale(1.15); }
  60% { transform: rotate(12deg) scale(1.1); }
}

.chev-btn:hover { transform: scale(1.1); }
.chev-btn:active { transform: scale(0.9); }

.field label { transition: color 0.2s ease, transform 0.2s ease; }
.field label i { display: inline-block; }
.field:focus-within label { color: var(--accent); transform: translateX(2px); }
.field:focus-within label i { animation: iconPop 0.45s cubic-bezier(0.34, 1.56, 0.64, 1); }
@keyframes iconPop {
  0% { transform: scale(1) rotate(0); }
  50% { transform: scale(1.5) rotate(-12deg); }
  100% { transform: scale(1) rotate(0); }
}

.btn-fx {
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s, background-color 0.2s, border-color 0.2s;
}
.btn-fx:hover { transform: translateY(-2px); }
.btn-fx:active { transform: translateY(0) scale(0.95); }
.btn-reset:hover i { animation: spinOnce 0.5s ease; }

@keyframes spinOnce { to { transform: rotate(180deg) scale(1.1); } }
</style>
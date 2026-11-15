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
          <p class="block text-[11px] text-hospital-muted">
            {{ description || (dateMode === 'single' ? 'Filtrá el resumen por fecha del pedido, sector o tipo de comida' : 'Filtrá las entregas por rango de fechas, sector o tipo de comida') }}
          </p>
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
    <div
      id="delivery-filters-panel"
      class="collapse-grid"
      :class="{ 'is-open': isOpen }"
      :inert="!isOpen ? '' : null"
    >
      <div class="collapse-inner">
        <div class="p-6 space-y-5">
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-4" :class="includePersonFilters ? 'xl:grid-cols-5' : 'xl:grid-cols-4'">
      <div v-if="dateMode === 'single'" class="field filter-item space-y-1.5" style="--i: 0">
        <label for="delivery-summary-date" class="flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-hospital-subtle">
          <i class="bi bi-calendar-event text-hospital-accent" aria-hidden="true"></i> {{ dateLabel || 'Fecha del pedido' }}
        </label>
        <input
          id="delivery-summary-date"
          type="date"
          :value="filters.fecha"
          class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all shadow-inner"
          @input="updateFilter('fecha', $event.target.value)"
        >
      </div>

      <div v-if="includePersonFilters" class="field filter-item space-y-1.5" style="--i: 1">
        <label for="authorized-meals-dni" class="flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-hospital-subtle">
          <i class="bi bi-person-vcard text-hospital-accent" aria-hidden="true"></i> DNI
        </label>
        <input
          id="authorized-meals-dni"
          type="search"
          inputmode="numeric"
          autocomplete="off"
          :value="filters.dni"
          placeholder="Ej. 12345678"
          class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all shadow-inner"
          @input="updateFilter('dni', $event.target.value.replace(/[^0-9]/g, ''))"
        >
      </div>

      <div v-if="includePersonFilters" class="field filter-item space-y-1.5" style="--i: 2">
        <label for="authorized-meals-name" class="flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-hospital-subtle">
          <i class="bi bi-person-lines-fill text-hospital-accent" aria-hidden="true"></i> Nombre y apellido
        </label>
        <input
          id="authorized-meals-name"
          type="search"
          autocomplete="off"
          :value="filters.nombre_apellido"
          placeholder="Ej. María Pérez"
          class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all shadow-inner"
          @input="updateFilter('nombre_apellido', $event.target.value.replace(/[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ ]/g, ''))"
        >
      </div>

      <div v-if="dateMode !== 'single'" class="field filter-item space-y-1.5" style="--i: 0">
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

      <div v-if="dateMode !== 'single'" class="field filter-item space-y-1.5" style="--i: 1">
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

      <div class="field filter-item space-y-1.5" :style="{ '--i': dateMode === 'single' ? (includePersonFilters ? 3 : 1) : 2 }">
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

      <div class="field filter-item space-y-1.5" :style="{ '--i': dateMode === 'single' ? (includePersonFilters ? 4 : 2) : 3 }">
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

          <div class="flex flex-col sm:flex-row justify-end items-center gap-3 pt-4 border-t border-hospital-border/50">
            <button
              type="button"
              class="w-full sm:w-auto px-5 py-2.5 text-xs font-semibold text-hospital-subtle bg-hospital-primary border border-hospital-border rounded-xl hover:bg-hospital-border/40 hover:text-hospital-strong transition-all cursor-pointer flex items-center justify-center gap-2 active:scale-95"
              @click="$emit('reset')"
            >
              <i class="bi bi-x-circle text-hospital-muted" aria-hidden="true"></i>
              Limpiar filtros
            </button>
            <button
              type="button"
              class="w-full sm:w-auto px-6 py-2.5 text-xs font-bold text-hospital-on-accent bg-hospital-accent rounded-xl hover:bg-hospital-accent-hover cursor-pointer transition-colors flex items-center justify-center gap-2 active:scale-95"
              @click="$emit('filter')"
            >
              <i class="bi bi-search" aria-hidden="true"></i>
              Aplicar filtros
            </button>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { ref } from 'vue';

const props = defineProps({
  filters: { type: Object, required: true },
  metadata: { type: Object, required: true },
  dateMode: { type: String, default: 'range', validator: value => ['range', 'single'].includes(value) },
  includePersonFilters: { type: Boolean, default: false },
  dateLabel: { type: String, default: '' },
  description: { type: String, default: '' }
});


const emit = defineEmits(['update:filters', 'filter', 'reset']);

const isOpen = ref(true);

//Funcion para actualizar los filtros
function updateFilter(key, value) {
  emit('update:filters', { ...props.filters, [key]: value });
}
</script>

<style scoped>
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

@media (prefers-reduced-motion: reduce) {
  .collapse-grid,
  .collapse-grid.is-open {
    transition: none;
  }

  .is-open .filter-item {
    animation: none;
  }
}
</style>

<template>
  <section class="bg-hospital-secondary border border-hospital-border rounded-3xl shadow-xl overflow-hidden transition-all duration-300 hover:border-hospital-accent/30 hover:shadow-2xl">

    <button
      type="button"
      class="hdr w-full bg-hospital-bar border-0 border-b border-hospital-border py-4 px-6 flex justify-between items-center text-left cursor-pointer select-none hover:bg-hospital-border/25 transition-colors duration-200"
      :aria-expanded="isOpen"
      aria-controls="delivery-filters-panel"
      @click="isOpen = !isOpen"
    >
      <span class="flex items-center gap-3">
        <span class="hdr-icon w-8 h-8 rounded-xl bg-hospital-soft border border-hospital-border text-hospital-accent flex items-center justify-center shadow-inner">
          <i class="bi bi-funnel-fill text-sm" aria-hidden="true"></i>
        </span>
        <span>
          <h4 class="block text-xs font-bold uppercase tracking-wider text-hospital-strong">Panel de Filtros y Búsqueda</h4>
          <p class="block text-[11px] text-hospital-muted">
            {{ description || (dateMode === 'single' ? 'Filtrá el resumen por fecha del pedido, sector o tipo de comida' : 'Filtrá las entregas por rango de fechas, sector o tipo de comida') }}
          </p>
        </span>
      </span>
      <span class="chev-btn w-8 h-8 rounded-xl bg-hospital-primary border border-hospital-border text-hospital-muted hover:text-hospital-strong hover:border-hospital-accent transition-all flex items-center justify-center">
        <i
          class="bi bi-chevron-down transform transition-transform duration-300"
          :class="{ 'rotate-180': !isOpen }"
          aria-hidden="true"
        ></i>
      </span>
    </button>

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
                @change="applyImmediate('fecha', $event.target.value)"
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
                @input="scheduleTextFilter('dni', $event.target.value.replace(/[^0-9]/g, ''))"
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
                @input="scheduleTextFilter('nombre_apellido', $event.target.value.replace(/[^A-Za-zÁÉÍÓÚÜÑáéíóúüñ ]/g, ''))"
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
                @change="applyImmediate('fecha_desde', $event.target.value)"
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
                @change="applyImmediate('fecha_hasta', $event.target.value)"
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
                @change="applyImmediate('sector_id', $event.target.value)"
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
                @change="applyImmediate('tipo_comida', $event.target.value)"
              >
                <option value="">Todos los tipos</option>
                <option v-for="mealType in metadata.tipos_comida" :key="mealType" :value="mealType">
                  {{ mealType }}
                </option>
              </select>
            </div>
          </div>

          <div
            class="filter-item flex flex-col sm:flex-row justify-end items-center gap-3 pt-4 border-t border-hospital-border/50"
            :style="{ '--i': (dateMode === 'single' ? 3 : 4) + (includePersonFilters ? 2 : 0) }"
          >
            <button
              type="button"
              class="btn-fx btn-reset w-full sm:w-auto px-5 py-2.5 text-xs font-semibold text-hospital-subtle bg-hospital-primary border border-hospital-border rounded-xl hover:bg-hospital-border/40 hover:text-hospital-strong transition-all cursor-pointer flex items-center justify-center gap-2 active:scale-95"
              @click="handleReset"
            >
              <i class="bi bi-x-circle text-hospital-muted" aria-hidden="true"></i>
              Limpiar filtros
            </button>
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<script setup>
import { onBeforeUnmount, ref } from 'vue';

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
let textFilterTimer = null;

function emitFilters(nextFilters) {
  emit('update:filters', nextFilters);
}

function applyImmediate(key, value) {
  if (textFilterTimer) {
    clearTimeout(textFilterTimer);
    textFilterTimer = null;
  }
  emitFilters({ ...props.filters, [key]: value });
  emit('filter');
}

function scheduleTextFilter(key, value) {
  emitFilters({ ...props.filters, [key]: value });
  if (textFilterTimer) clearTimeout(textFilterTimer);
  textFilterTimer = setTimeout(() => {
    textFilterTimer = null;
    emit('filter');
  }, 350);
}

function handleReset() {
  if (textFilterTimer) {
    clearTimeout(textFilterTimer);
    textFilterTimer = null;
  }
  emit('reset');
}

onBeforeUnmount(() => {
  if (textFilterTimer) clearTimeout(textFilterTimer);
});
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

@media (prefers-reduced-motion: reduce) {
  .collapse-grid,
  .collapse-grid.is-open {
    transition: none;
  }

  .is-open .filter-item,
  .hdr:hover .hdr-icon,
  .field:focus-within label i,
  .btn-reset:hover i,
  .btn-search:hover i { animation: none; }

  .hdr-icon,
  .chev-btn,
  .field label,
  .btn-fx { transition: none; }

  .chev-btn:hover,
  .chev-btn:active,
  .btn-fx:hover { transform: none; }

  .btn-shine::before { display: none; }
}
</style>

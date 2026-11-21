<!-- src/modules/requests/RequestFilters.vue -->
<template>
  <section
    class="bg-hospital-secondary border border-hospital-border rounded-3xl shadow-xl overflow-hidden transition-all duration-300 hover:border-hospital-accent/30 hover:shadow-2xl"
  >
    <!-- Header del Panel de Filtros -->
    <div
      class="hdr bg-hospital-bar border-b border-hospital-border py-4 px-6 flex justify-between items-center cursor-pointer select-none transition-colors duration-200 hover:bg-hospital-border/25"
      @click="isOpen = !isOpen"
    >
      <div class="flex items-center gap-3">
        <div
          class="hdr-icon w-8 h-8 rounded-xl bg-hospital-soft border border-hospital-border text-hospital-accent flex items-center justify-center shadow-inner"
        >
          <i class="bi bi-funnel-fill text-sm" aria-hidden="true"></i>
        </div>
        <div>
          <div class="flex items-center gap-2">
            <h4 class="text-xs font-bold uppercase tracking-wider text-hospital-strong m-0">
              Panel de Filtros y Búsqueda
            </h4>
            <span
              v-if="filtrosActivos > 0"
              class="inline-flex items-center rounded-full bg-hospital-soft border border-hospital-border px-2 py-0.5 text-[11px] font-semibold text-hospital-accent"
            >
              {{ filtrosActivos }} {{ filtrosActivos === 1 ? 'activo' : 'activos' }}
            </span>
          </div>
          <p class="text-[11px] text-hospital-muted m-0">
            Filtre los pedidos por rango de fechas, estado, comida o tipo de menú
          </p>
        </div>
      </div>

      <button
        type="button"
        class="chev-btn w-8 h-8 rounded-xl bg-hospital-primary border border-hospital-border text-hospital-muted hover:text-hospital-strong hover:border-hospital-accent transition-all flex items-center justify-center cursor-pointer focus:outline-none"
        :aria-expanded="isOpen"
        aria-controls="request-filters-collapse"
      >
        <i
          class="bi bi-chevron-down transform transition-transform duration-500"
          :class="{ 'rotate-180': !isOpen }"
          aria-hidden="true"
        ></i>
      </button>
    </div>

    <!-- Contenido con animación de despliegue -->
    <div
      id="request-filters-collapse"
      class="collapse-grid"
      :class="{ 'is-open': isOpen }"
      :inert="!isOpen ? '' : null"
    >
      <div class="collapse-inner">
        <form class="p-6 space-y-5" @submit.prevent="emit('filter')">
          <!-- Cuadrícula de Filtros -->
          <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5 gap-4">
            <!-- Desde -->
            <div class="field filter-item space-y-1.5" style="--i: 0">
              <label
                for="request-start"
                class="text-[11px] font-bold uppercase tracking-wider text-hospital-subtle flex items-center gap-1.5"
              >
                <i class="bi bi-calendar-event text-hospital-accent" aria-hidden="true"></i> Desde
              </label>

              <div class="relative">
                <button
                  type="button"
                  :disabled="loading"
                  class="flex w-full items-center justify-between bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3.5 py-2.5 text-left focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all shadow-inner cursor-pointer disabled:opacity-50"
                  @click="abrirCalendario(desdeInput)"
                >
                  <span>{{ filters.fechainicio ? formatoCorto(filters.fechainicio) : 'Cualquier fecha' }}</span>
                  <i class="bi bi-calendar3 text-hospital-accent" aria-hidden="true"></i>
                </button>

                <input
                  ref="desdeInput"
                  id="request-start"
                  type="date"
                  tabindex="-1"
                  :value="filters.fechainicio"
                  :disabled="loading"
                  class="pointer-events-none absolute inset-0 size-full opacity-0"
                  aria-hidden="true"
                  @input="actualizarCampo('fechainicio', $event.target.value, true)"
                >
              </div>
            </div>

            <!-- Hasta -->
            <div class="field filter-item space-y-1.5" style="--i: 1">
              <label
                for="request-end"
                class="text-[11px] font-bold uppercase tracking-wider text-hospital-subtle flex items-center gap-1.5"
              >
                <i class="bi bi-calendar-check text-hospital-accent" aria-hidden="true"></i> Hasta
              </label>

              <div class="relative">
                <button
                  type="button"
                  :disabled="loading"
                  class="flex w-full items-center justify-between bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3.5 py-2.5 text-left focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all shadow-inner cursor-pointer disabled:opacity-50"
                  @click="abrirCalendario(hastaInput)"
                >
                  <span>{{ filters.fechafin ? formatoCorto(filters.fechafin) : 'Cualquier fecha' }}</span>
                  <i class="bi bi-calendar3 text-hospital-accent" aria-hidden="true"></i>
                </button>

                <input
                  ref="hastaInput"
                  id="request-end"
                  type="date"
                  tabindex="-1"
                  :value="filters.fechafin"
                  :disabled="loading"
                  class="pointer-events-none absolute inset-0 size-full opacity-0"
                  aria-hidden="true"
                  @input="actualizarCampo('fechafin', $event.target.value, true)"
                >
              </div>
            </div>

            <!-- Estado -->
            <div class="field filter-item space-y-1.5" style="--i: 2">
              <label
                for="request-status"
                class="text-[11px] font-bold uppercase tracking-wider text-hospital-subtle flex items-center gap-1.5"
              >
                <i class="bi bi-activity text-hospital-accent" aria-hidden="true"></i> Estado
              </label>

              <select
                id="request-status"
                :value="filters.estado"
                :disabled="loading"
                class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all cursor-pointer shadow-inner disabled:opacity-50"
                @change="actualizarCampo('estado', $event.target.value, true)"
              >
                <option value="">Todos los estados</option>
                <option value="Confirmado">Confirmado</option>
                <option value="Autorizado">Autorizado</option>
                <option value="Rechazado">Rechazado</option>
              </select>
            </div>

            <!-- Comida -->
            <div class="field filter-item space-y-1.5" style="--i: 3">
              <label
                for="request-meal"
                class="text-[11px] font-bold uppercase tracking-wider text-hospital-subtle flex items-center gap-1.5"
              >
                <i class="bi bi-egg-fried text-hospital-accent" aria-hidden="true"></i> Comida
              </label>

              <select
                id="request-meal"
                :value="filters.tipo_comida"
                :disabled="loading"
                class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all cursor-pointer shadow-inner disabled:opacity-50"
                @change="actualizarCampo('tipo_comida', $event.target.value, true)"
              >
                <option value="">Todas las comidas</option>
                <option
                  v-for="comida in comidas"
                  :key="comida"
                  :value="comida"
                >
                  {{ comida }}
                </option>
              </select>
            </div>

            <!-- Menú -->
            <div class="field filter-item space-y-1.5" style="--i: 4">
              <label
                for="request-menu"
                class="text-[11px] font-bold uppercase tracking-wider text-hospital-subtle flex items-center gap-1.5"
              >
                <i class="bi bi-cup-hot text-hospital-accent" aria-hidden="true"></i> Menú
              </label>

              <select
                id="request-menu"
                :value="filters.tipo_menu"
                :disabled="loading"
                class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all cursor-pointer shadow-inner disabled:opacity-50"
                @change="actualizarCampo('tipo_menu', $event.target.value, true)"
              >
                <option value="">Todos los menús</option>
                <option
                  v-for="menu in menus"
                  :key="menu"
                  :value="menu"
                >
                  {{ menu }}
                </option>
              </select>
            </div>
          </div>

          <!-- Barra Inferior con Botones de Acción -->
          <div
            class="filter-item flex flex-col sm:flex-row justify-end items-center gap-3 pt-4 border-t border-hospital-border/50"
            style="--i: 5"
          >
            <button
              type="button"
              :disabled="loading"
              class="btn-fx btn-reset w-full sm:w-auto px-5 py-2.5 text-xs font-semibold text-hospital-subtle bg-hospital-primary border border-hospital-border rounded-xl hover:bg-hospital-border/40 hover:text-hospital-strong transition-all cursor-pointer flex items-center justify-center gap-2 active:scale-95 disabled:opacity-50"
              @click="emit('reset')"
            >
              <i class="bi bi-x-circle text-hospital-muted" aria-hidden="true"></i> Limpiar Filtros
            </button>

            <button
              type="submit"
              :disabled="loading"
              class="btn-fx btn-shine btn-search relative overflow-hidden w-full sm:w-auto px-6 py-2.5 text-xs font-bold text-hospital-on-accent bg-hospital-accent rounded-xl hover:bg-hospital-accent-hover transition-all cursor-pointer flex items-center justify-center gap-2 shadow-lg shadow-hospital-accent/20 hover:shadow-hospital-accent/40 active:scale-95 disabled:opacity-50"
            >
              <i class="bi bi-search" aria-hidden="true"></i> Aplicar Filtros
            </button>
          </div>
        </form>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed, ref } from 'vue';
import { formatoCorto } from '../../utils/fechas';

const props = defineProps({
  filters: {
    type: Object,
    required: true
  },
  loading: Boolean
});

const emit = defineEmits(['update:filters', 'filter', 'reset']);

const comidas = ['Desayuno', 'Almuerzo', 'Merienda', 'Cena'];
const menus = ['General', 'Vegetariano', 'Celiaco'];
const isOpen = ref(true);
const desdeInput = ref(null);
const hastaInput = ref(null);

const filtrosActivos = computed(() =>
  Object.values(props.filters || {}).filter(valor => Boolean(valor)).length
);

function abrirCalendario(input) {
  if (!input || input.disabled) return;

  if (typeof input.showPicker === 'function') {
    input.showPicker();
  } else {
    input.focus();
  }
}

function actualizarCampo(campo, valor, aplicarInmediato = false) {
  emit('update:filters', {
    ...props.filters,
    [campo]: valor
  });

  if (aplicarInmediato) {
    emit('filter');
  }
}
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
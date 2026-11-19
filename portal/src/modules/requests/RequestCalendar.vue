<template>
  <section
    class="anim-rise rounded-2xl border border-hospital-border
           bg-hospital-secondary/90 backdrop-blur-md p-5 shadow-xl
           transition-all duration-300 hover:border-hospital-accent/30"
    style="--d: 120ms"
  >
    <div class="flex flex-col gap-3 sm:flex-row sm:items-start sm:justify-between">
      <div>
        <h2 class="font-bold text-hospital-strong m-0 flex items-center gap-2">
          <i class="bi bi-calendar3-week text-hospital-accent"></i>
          <span>Días del pedido</span>
        </h2>

        <p class="mt-1 text-sm text-hospital-muted m-0">
          Presioná una fecha seleccionada para excluirla.
        </p>
      </div>

      <div
        v-if="dates.length > 0"
        class="flex flex-wrap items-center gap-2 text-xs font-semibold"
      >
        <span class="rounded-full border border-emerald-600/40 bg-emerald-950/30 px-3 py-1 text-emerald-400">
          {{ selectedCount }} {{ selectedCount === 1 ? 'activa' : 'activas' }}
        </span>

        <span class="rounded-full border border-hospital-border bg-hospital-primary px-3 py-1 text-hospital-muted">
          {{ excluded.length }} {{ excluded.length === 1 ? 'excluida' : 'excluidas' }}
        </span>

        <span class="rounded-full border border-hospital-border bg-hospital-primary px-3 py-1 text-hospital-subtle">
          {{ dates.length }} {{ dates.length === 1 ? 'día' : 'días' }}
        </span>
      </div>
    </div>

    <Transition name="fade-slide" mode="out-in">
      <div
        v-if="!from"
        key="no-from"
        class="mt-4 rounded-xl border border-dashed border-hospital-border bg-hospital-primary/40 p-6 text-center text-sm text-hospital-muted"
      >
        <i class="bi bi-calendar-plus mb-1.5 block text-xl text-hospital-accent/80"></i>
        <span>Elegí una fecha inicial para mostrar el calendario.</span>
      </div>

      <div
        v-else-if="dates.length === 0"
        key="invalid-range"
        role="alert"
        class="mt-4 rounded-xl border border-red-600/50 bg-red-950/20 p-4 text-sm text-red-400 flex items-center gap-2.5"
      >
        <i class="bi bi-exclamation-circle-fill shrink-0"></i>
        <span>La fecha final no puede ser anterior a la inicial.</span>
      </div>

      <TransitionGroup
        v-else
        key="days-grid"
        tag="div"
        name="day-card"
        class="mt-4 grid grid-cols-2 gap-3
               sm:grid-cols-3 lg:grid-cols-5 xl:grid-cols-7"
      >
        <button
          v-for="(fecha, index) in dates"
          :key="fecha"
          :style="{ '--i': Math.min(index, 20) }"
          type="button"
          :disabled="estaOcupada(fecha)"
          :aria-pressed="!estaOcupada(fecha) && !estaExcluida(fecha)"
          :class="clasesFecha(fecha)"
          @click="alternarFecha(fecha)"
        >
          <span class="flex items-center justify-between gap-1 text-[11px] font-semibold uppercase tracking-wider opacity-80">
            <span>{{ nombreDia(fecha) }}</span>
            <i :class="iconoEstado(fecha)" aria-hidden="true"></i>
          </span>

          <span class="mt-1.5 block text-base font-bold tracking-tight tabular-nums">
            {{ mostrarFecha(fecha) }}
          </span>

          <span
            class="mt-2 inline-block rounded-full px-2 py-0.5 text-[11px] font-semibold"
            :class="clasesBadgeEstado(fecha)"
          >
            {{ estadoFecha(fecha) }}
          </span>
        </button>
      </TransitionGroup>
    </Transition>

    <div class="mt-5 flex flex-wrap items-center justify-between gap-3 border-t border-hospital-border/70 pt-3.5 text-xs">
      <div class="flex flex-wrap gap-4">
        <span class="inline-flex items-center gap-1.5 font-medium text-emerald-400">
          <span class="h-2.5 w-2.5 rounded-full bg-emerald-400 shadow-sm shadow-emerald-400/50"></span>
          <span>Seleccionada</span>
        </span>

        <span class="inline-flex items-center gap-1.5 font-medium text-hospital-muted">
          <span class="h-2.5 w-2.5 rounded-full bg-hospital-muted/70"></span>
          <span>Excluida</span>
        </span>

        <span class="inline-flex items-center gap-1.5 font-medium text-red-400">
          <span class="h-2.5 w-2.5 rounded-full bg-red-500 shadow-sm shadow-red-500/50"></span>
          <span>Ya tiene pedido</span>
        </span>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  from: {
    type: String,
    default: ''
  },
  to: {
    type: String,
    default: ''
  },
  periodicity: {
    type: String,
    default: 'Diario'
  },
  excluded: {
    type: Array,
    default: () => []
  },
  occupied: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['update:excluded'])

const dates = computed(() => {
  if (!props.from) return []

  const final = props.to || props.from
  const inicio = convertirFecha(props.from)
  const fin = convertirFecha(final)

  if (fin < inicio) return []

  const resultado = []
  let actual = inicio

  while (actual <= fin) {
    resultado.push(actual.toISOString().slice(0, 10))
    actual = sumarDias(actual, 1)
  }

  return resultado
})

const selectedCount = computed(() =>
  dates.value.filter(
    fecha => !estaOcupada(fecha) && !estaExcluida(fecha)
  ).length
)

function convertirFecha(fecha) {
  return new Date(`${fecha}T00:00:00Z`)
}

function sumarDias(fecha, cantidad) {
  return new Date(fecha.getTime() + cantidad * 86400000)
}

function estaOcupada(fecha) {
  return props.occupied.some(
    pedido => pedido.fecha === fecha
  )
}

function estaExcluida(fecha) {
  return props.excluded.includes(fecha)
}

function alternarFecha(fecha) {
  if (estaOcupada(fecha)) return

  const nuevasExclusiones = estaExcluida(fecha)
    ? props.excluded.filter(item => item !== fecha)
    : [...props.excluded, fecha]

  emit('update:excluded', nuevasExclusiones)
}

function estadoFecha(fecha) {
  if (estaOcupada(fecha)) return 'Ocupada'
  if (estaExcluida(fecha)) return 'Excluida'
  return 'Seleccionada'
}

function iconoEstado(fecha) {
  if (estaOcupada(fecha)) return 'bi bi-lock-fill'
  if (estaExcluida(fecha)) return 'bi bi-dash-circle'
  return 'bi bi-check-circle-fill'
}

function clasesBadgeEstado(fecha) {
  if (estaOcupada(fecha)) {
    return 'bg-red-950/60 text-red-400 border border-red-700/40'
  }

  if (estaExcluida(fecha)) {
    return 'bg-hospital-secondary text-hospital-muted border border-hospital-border'
  }

  return 'bg-emerald-950/50 text-emerald-400 border border-emerald-600/40'
}

function clasesFecha(fecha) {
  const base =
    'day-tile relative min-w-0 overflow-hidden rounded-xl border ' +
    'p-3.5 text-left shadow-sm select-none ' +
    'transition-all duration-200'

  if (estaOcupada(fecha)) {
    return `${base} cursor-not-allowed border-red-600/70 bg-red-950/20 ` +
           `text-red-400 opacity-85`
  }

  if (estaExcluida(fecha)) {
    return `${base} cursor-pointer border-hospital-border bg-hospital-primary/60 ` +
           `text-hospital-muted opacity-75 hover:opacity-100 hover:border-hospital-accent/40 active:scale-95`
  }

  return `${base} day-tile--active cursor-pointer border-hospital-accent/80 bg-hospital-primary ` +
         `text-hospital-strong shadow-md hover:-translate-y-0.5 hover:border-hospital-accent hover:shadow-lg active:scale-95`
}

function nombreDia(fecha) {
  return new Intl.DateTimeFormat('es-AR', {
    weekday: 'short',
    timeZone: 'UTC'
  }).format(convertirFecha(fecha))
}

function mostrarFecha(fecha) {
  return new Intl.DateTimeFormat('es-AR', {
    day: '2-digit',
    month: '2-digit',
    timeZone: 'UTC'
  }).format(convertirFecha(fecha))
}
</script>

<style scoped>
@keyframes rise {
  from { opacity: 0; transform: translateY(16px) scale(0.985); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}
.anim-rise {
  animation: rise 0.55s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  animation-delay: var(--d, 0ms);
}

.day-card-enter-active {
  animation: dayIn 0.36s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  animation-delay: calc(var(--i, 0) * 25ms);
}
.day-card-leave-active {
  display: none;
}
@keyframes dayIn {
  from { opacity: 0; transform: translateY(10px) scale(0.95); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}

.day-tile--active::before {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(120deg, transparent 25%, rgba(255, 255, 255, 0.14) 50%, transparent 75%);
  transform: translateX(-140%);
  transition: transform 0.65s ease;
  pointer-events: none;
}
.day-tile--active:hover::before {
  transform: translateX(140%);
}

.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: opacity 0.22s ease, transform 0.22s ease;
}
.fade-slide-enter-from,
.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}

@media (prefers-reduced-motion: reduce) {
  .anim-rise, .day-card-enter-active { animation: none !important; }
  .day-tile, .fade-slide-enter-active, .fade-slide-leave-active { transition: none; }
  .day-tile--active:hover { transform: none; }
  .day-tile--active::before { display: none; }
}
</style>
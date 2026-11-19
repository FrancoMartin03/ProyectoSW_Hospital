<template>
  <section
    class="rounded-2xl border border-hospital-border
           bg-hospital-secondary p-5"
  >
    <h2 class="font-bold text-hospital-strong">
      Días del pedido
    </h2>

    <p class="mt-1 text-sm text-hospital-muted">
      Presioná una fecha seleccionada para excluirla.
    </p>

    <p
      v-if="!from"
      class="mt-4 text-sm text-hospital-muted"
    >
      Elegí una fecha inicial para mostrar el calendario.
    </p>

    <p
      v-else-if="dates.length === 0"
      class="mt-4 text-sm text-red-500"
    >
      La fecha final no puede ser anterior a la inicial.
    </p>

    <div
      v-else
      class="mt-4 grid grid-cols-2 gap-3
             sm:grid-cols-3 lg:grid-cols-5 xl:grid-cols-7"
    >
      <button
        v-for="fecha in dates"
        :key="fecha"
        type="button"
        :disabled="estaOcupada(fecha)"
        :class="clasesFecha(fecha)"
        @click="alternarFecha(fecha)"
      >
        <span class="block text-xs">
          {{ nombreDia(fecha) }}
        </span>

        <span class="block font-semibold">
          {{ mostrarFecha(fecha) }}
        </span>

        <span class="mt-1 block text-[11px] font-medium">
          {{ estadoFecha(fecha) }}
        </span>
      </button>
    </div>

    <div class="mt-4 flex flex-wrap gap-4 text-xs">
      <span class="text-emerald-500">■ Seleccionada</span>
      <span class="text-hospital-muted">■ Excluida</span>
      <span class="text-red-500">■ Ya tiene pedido</span>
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

function clasesFecha(fecha) {
  const base =
    'min-w-0 overflow-hidden rounded-xl border ' +
    'bg-hospital-primary p-3 text-center shadow-sm ' +
    'transition-colors'

  if (estaOcupada(fecha)) {
    return `${base} cursor-not-allowed border-red-600
            text-red-500`
  }

  if (estaExcluida(fecha)) {
    return `${base} border-hospital-border
            text-hospital-muted line-through`
  }

  return `${base} border-hospital-accent
          text-hospital-accent`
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

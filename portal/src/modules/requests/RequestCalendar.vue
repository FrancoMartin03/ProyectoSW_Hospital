<template>
  <section
    class="rounded-2xl border border-hospital-border
           bg-hospital-secondary/90 p-5 shadow-xl backdrop-blur-md"
  >
    <div class="flex flex-wrap items-start justify-between gap-3">
      <div>
        <h2 class="font-bold text-hospital-strong">
          Días del pedido
        </h2>

        <p class="mt-1 text-sm text-hospital-muted">
          <template v-if="!from">
            Elegí directamente en el calendario
            {{ periodicity === 'Diario' ? 'el día' : 'el inicio del período' }}.
          </template>
          <template v-else-if="periodicity === 'Diario'">
            Tocá otro día para cambiar la fecha del pedido.
          </template>
          <template v-else>
            Tocá un día del período para excluirlo o volver a incluirlo.
            Tocá otro período para seleccionarlo.
          </template>
        </p>
      </div>

      <span
        v-if="from"
        class="rounded-full border border-hospital-border
               bg-hospital-primary px-3 py-1 text-xs text-hospital-muted"
      >
        {{ dates.length }} {{ dates.length === 1 ? 'día en el rango' : 'días en el rango' }}
      </span>
    </div>

    <p
      v-if="from && dates.length === 0"
      class="mt-4 text-sm text-red-500"
    >
      La fecha final no puede ser anterior a la inicial.
    </p>

    <div v-else class="mt-5">
      <div class="mb-4 flex items-center justify-between">
        <button
          type="button"
          class="nav-btn flex size-10 items-center justify-center rounded-xl
                 border border-hospital-border bg-hospital-primary
                 text-hospital-strong hover:border-hospital-accent/50"
          title="Mes anterior"
          aria-label="Mostrar mes anterior"
          @click="moverMes(-1)"
        >
          <i class="bi bi-chevron-left"></i>
        </button>

        <strong class="capitalize text-hospital-strong">
          {{ tituloMes }}
        </strong>

        <button
          type="button"
          class="nav-btn flex size-10 items-center justify-center rounded-xl
                 border border-hospital-border bg-hospital-primary
                 text-hospital-strong hover:border-hospital-accent/50"
          title="Mes siguiente"
          aria-label="Mostrar mes siguiente"
          @click="moverMes(1)"
        >
          <i class="bi bi-chevron-right"></i>
        </button>
      </div>

      <div class="grid grid-cols-7 gap-1.5 text-center text-xs">
        <span
          v-for="(dia, indice) in DIAS"
          :key="indice"
          class="py-1 font-bold text-hospital-muted"
        >
          {{ dia }}
        </span>

        <button
          v-for="fecha in celdas"
          :key="fecha"
          type="button"
          :disabled="esAnteriorAlMinimo(fecha)"
          :class="clasesFecha(fecha)"
          :title="estadoFecha(fecha)"
          @click="seleccionarFecha(fecha)"
        >
          <span>{{ Number(fecha.slice(8)) }}</span>

          <span
            v-if="estaExcluida(fecha)"
            class="pointer-events-none absolute left-1/2 top-1/2 h-px w-[78%]
                   -translate-x-1/2 -translate-y-1/2 -rotate-45
                   bg-hospital-muted/80"
            aria-hidden="true"
          ></span>

          <span
            v-if="estaEnRango(fecha)"
            class="absolute right-1.5 top-1.5 size-1.5 rounded-full"
            :class="colorEstado(fecha)"
            aria-hidden="true"
          ></span>
        </button>
      </div>

      <div class="mt-4 flex flex-wrap gap-x-5 gap-y-2 text-xs">
        <span class="flex items-center gap-1.5 text-emerald-500">
          <span class="size-2 rounded-full bg-emerald-500"></span>
          Incluida
        </span>

        <span class="flex items-center gap-1.5 text-hospital-muted">
          <span class="size-2 rounded-full bg-hospital-muted"></span>
          Excluida
        </span>

        <span class="flex items-center gap-1.5 text-red-500">
          <span class="size-2 rounded-full bg-red-500"></span>
          Ya tiene pedido · tocá para excluir
        </span>
      </div>
    </div>
  </section>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import {
  aDate,
  aIso,
  hoyIso,
  lunesDe,
  sumarDias
} from '../../utils/fechas'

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
  },
  minDate: {
    type: String,
    default: ''
  }
})

const emit = defineEmits([
  'update:excluded',
  'select-date'
])

const DIAS = ['L', 'M', 'M', 'J', 'V', 'S', 'D']

// Mes visible. Prioriza la selección, después la primera fecha disponible.
const mes = ref((props.from || props.minDate || hoyIso()).slice(0, 7))

const primero = computed(() => `${mes.value}-01`)

// Genera siempre seis semanas, igual que el calendario de Autorizaciones.
const celdas = computed(() => {
  const inicio = lunesDe(primero.value)

  return Array.from(
    { length: 42 },
    (_, indice) => sumarDias(inicio, indice)
  )
})

const tituloMes = computed(() =>
  aDate(primero.value).toLocaleDateString('es-AR', {
    month: 'long',
    year: 'numeric'
  })
)

// Conserva el rango completo; las exclusiones cambian su estado, no lo eliminan.
const dates = computed(() => {
  if (!props.from) return []

  const final = props.to || props.from
  const inicio = aDate(props.from)
  const fin = aDate(final)

  if (fin < inicio) return []

  const resultado = []

  for (
    let actual = inicio;
    actual <= fin;
    actual = new Date(
      actual.getFullYear(),
      actual.getMonth(),
      actual.getDate() + 1
    )
  ) {
    resultado.push(aIso(actual))
  }

  return resultado
})

const fechasDelRango = computed(() => new Set(dates.value))

function moverMes(cantidad) {
  const fecha = aDate(primero.value)

  mes.value = aIso(
    new Date(
      fecha.getFullYear(),
      fecha.getMonth() + cantidad,
      1
    )
  ).slice(0, 7)
}

function estaEnRango(fecha) {
  return fechasDelRango.value.has(fecha)
}

function estaOcupada(fecha) {
  return props.occupied.some(
    pedido => pedido.fecha === fecha
  )
}

function estaExcluida(fecha) {
  return props.excluded.includes(fecha)
}

function esAnteriorAlMinimo(fecha) {
  return Boolean(props.minDate && fecha < props.minDate)
}

function seleccionarFecha(fecha) {
  if (esAnteriorAlMinimo(fecha)) return

  if (estaOcupada(fecha)) {
    if (estaEnRango(fecha)) {
      const nuevasExclusiones = estaExcluida(fecha)
        ? props.excluded.filter(item => item !== fecha)
        : [...props.excluded, fecha]

      emit('update:excluded', nuevasExclusiones)
    }
    return
  }

  if (!estaEnRango(fecha)) {
    emit('select-date', fecha)
    return
  }

  if (props.periodicity === 'Diario') return

  const nuevasExclusiones = estaExcluida(fecha)
    ? props.excluded.filter(item => item !== fecha)
    : [...props.excluded, fecha]

  emit('update:excluded', nuevasExclusiones)
}

function estadoFecha(fecha) {
  if (esAnteriorAlMinimo(fecha)) return 'Fecha no disponible'
  if (estaExcluida(fecha)) {
    return estaOcupada(fecha)
      ? 'Excluida · tocar para volver a incluir'
      : 'Excluida'
  }
  if (estaOcupada(fecha)) return 'Ya tiene pedido · tocar para excluir'
  if (!estaEnRango(fecha)) {
    return props.periodicity === 'Diario'
      ? 'Elegir este día'
      : 'Elegir este período'
  }
  if (estaExcluida(fecha)) return 'Excluida'
  return 'Incluida'
}

function colorEstado(fecha) {
  if (estaExcluida(fecha)) return 'bg-hospital-muted'
  if (estaOcupada(fecha)) return 'bg-red-500'
  return 'bg-emerald-500'
}

function clasesFecha(fecha) {
  const base =
    'relative min-h-12 rounded-lg border py-2 font-medium transition-all'

  const fueraDelMes =
    fecha.slice(0, 7) !== mes.value
      ? ' opacity-40'
      : ''

  if (esAnteriorAlMinimo(fecha)) {
    return `${base}${fueraDelMes} cursor-not-allowed border-transparent
            text-hospital-muted opacity-30`
  }

  if (estaExcluida(fecha)) {
    return `${base}${fueraDelMes} border-hospital-border
            bg-hospital-primary text-hospital-muted
            hover:border-hospital-accent/50`
  }

  if (estaOcupada(fecha)) {
    return `${base}${fueraDelMes} cursor-pointer border-red-600/60
            bg-hospital-soft font-bold text-red-500`
  }

  if (!estaEnRango(fecha)) {
    return `${base}${fueraDelMes} cursor-pointer border-transparent
            text-hospital-muted hover:border-hospital-accent/50
            hover:bg-hospital-primary hover:text-hospital-strong`
  }

  return `${base}${fueraDelMes} border-hospital-border
          bg-hospital-soft font-bold text-hospital-strong
          hover:border-hospital-accent hover:text-hospital-accent`
}

// Cuando cambia la selección o se conoce la primera fecha disponible,
// muestra automáticamente el mes correspondiente.
watch(
  [() => props.from, () => props.minDate],
  ([nuevaFecha, nuevaMinima]) => {
    const referencia = nuevaFecha || nuevaMinima
    if (referencia) mes.value = referencia.slice(0, 7)
  },
  { immediate: true }
)
</script>

<style scoped>
.nav-btn {
  transition:
    transform 0.2s ease,
    border-color 0.2s ease;
}

.nav-btn:hover {
  transform: translateY(-1px);
}
</style>

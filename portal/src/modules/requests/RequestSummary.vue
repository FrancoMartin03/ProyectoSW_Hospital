<template>
  <section
    class="rounded-2xl border border-hospital-border
           bg-hospital-secondary p-5"
  >
    <h2 class="font-bold text-hospital-strong">
      {{ editing ? 'Revisá los cambios' : 'Resumen del pedido' }}
    </h2>

    <p class="mt-1 text-sm text-hospital-muted">
      {{
        editing
          ? 'Comprobá las personas, comidas y condiciones antes de guardar.'
          : 'Revisá las fechas, personas, menús y condiciones antes de guardar.'
      }}
    </p>

    <p
      v-if="previewLoading"
      role="status"
      class="mt-3 flex items-center gap-2 text-sm text-hospital-muted"
    >
      <i class="bi bi-arrow-repeat animate-spin text-hospital-accent"></i>
      Calculando condiciones…
    </p>

    <p
      v-else-if="previewError && preview.length === 0"
      role="alert"
      class="mt-3 text-sm text-red-500"
    >
      {{ previewError }}
    </p>

    <div v-if="!editing" class="mt-5">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <h3 class="font-semibold text-hospital-strong">
          Fechas incluidas
        </h3>

        <span class="text-sm text-hospital-muted">
          {{ dates.length }} {{ dates.length === 1 ? 'día' : 'días' }}
        </span>
      </div>

      <p
        v-if="dates.length === 0"
        class="mt-2 text-sm text-hospital-muted"
      >
        Todavía no seleccionaste fechas.
      </p>

      <div
        v-else
        class="mt-3 max-h-48 space-y-2 overflow-y-auto rounded-xl
               border border-hospital-border p-3"
      >
        <div
          v-for="fecha in dates"
          :key="fecha"
          class="flex flex-wrap items-center justify-between gap-2
                 rounded-lg bg-hospital-primary px-3 py-2 text-sm"
        >
          <span class="font-medium text-hospital-strong">
            {{ formatearFecha(fecha) }}
          </span>

          <span class="text-hospital-muted">
            {{ totalAssignments }}
            {{ totalAssignments === 1 ? 'asignación' : 'asignaciones' }}
          </span>
        </div>
      </div>
    </div>

    <div
      v-if="totalAssignments === 0"
      class="mt-6 rounded-xl border border-dashed border-hospital-border
             bg-hospital-primary/60 px-5 py-8 text-center"
    >
      <div
        class="mx-auto flex size-12 items-center justify-center rounded-full
               border border-hospital-border bg-hospital-soft
               text-xl text-hospital-accent"
      >
        <i class="bi bi-person-plus"></i>
      </div>

      <h3 class="mt-3 font-semibold text-hospital-strong">
        Todavía no agregaste personas
      </h3>

      <p class="mx-auto mt-1 max-w-md text-sm text-hospital-muted">
        Seleccioná el personal o los residentes y asignales una comida.
        Acá vas a ver los cupos disponibles, los tipos de menú y quiénes
        quedan como excepción.
      </p>
    </div>

    <div v-else class="mt-6 grid gap-4 lg:grid-cols-2">
      <article
        v-for="item in mealSummariesWithPeople"
        :key="item.meal"
        class="rounded-xl border border-hospital-border
               bg-hospital-primary p-4"
      >
        <div class="flex items-center justify-between gap-3">
          <h3 class="font-bold text-hospital-strong">
            {{ item.meal }}
          </h3>

          <div class="text-right text-sm">
            <span class="block text-hospital-muted">
              {{ item.total }}
              {{ item.total === 1 ? 'persona' : 'personas' }}
            </span>

            <span
              :class="
                item.available > 0
                  ? 'text-emerald-500'
                  : 'text-hospital-muted'
              "
            >
              {{ item.available }}
              {{
                item.available === 1
                  ? 'cupo disponible'
                  : 'cupos disponibles'
              }}
            </span>
          </div>
        </div>

        <div class="mt-3 grid min-w-0 grid-cols-2 gap-2">
          <div
            class="flex min-w-0 flex-col items-center rounded-lg border
                   border-emerald-700/50 p-2 text-center"
          >
            <span
              class="block whitespace-nowrap text-xs leading-tight
                     text-hospital-muted"
            >
              Regulares
            </span>
            <strong class="text-emerald-500">{{ item.regular }}</strong>
          </div>

          <div
            class="flex min-w-0 flex-col items-center rounded-lg border
                   border-amber-700/50 p-2 text-center"
          >
            <span
              class="block whitespace-nowrap text-xs leading-tight
                     text-hospital-muted"
            >
              Excepciones
            </span>
            <strong class="text-amber-500">{{ item.exception }}</strong>
          </div>
        </div>

        <div class="mt-3">
          <h4 class="text-xs font-semibold uppercase text-hospital-muted">
            Por tipo de menú
          </h4>

          <p
            v-if="Object.keys(item.byMenu).length === 0"
            class="mt-2 text-sm text-hospital-muted"
          >
            Sin personas asignadas.
          </p>

          <ul v-else class="mt-2 space-y-1 text-sm">
            <li
              v-for="(cantidad, menu) in item.byMenu"
              :key="menu"
              class="flex justify-between gap-3"
            >
              <span>{{ menu }}</span>
              <strong>{{ cantidad }}</strong>
            </li>
          </ul>
        </div>

        <details v-if="item.people.length > 0" class="mt-3">
          <summary class="cursor-pointer text-sm font-semibold text-hospital-accent">
            Ver personas
          </summary>

          <ul class="mt-2 space-y-2">
            <li
              v-for="(persona, indice) in item.people"
              :key="persona.dni"
              class="rounded-lg border border-hospital-border p-2 text-sm"
            >
              <div class="flex items-start justify-between gap-3">
                <div>
                  <span class="block">
                    {{ persona.name }}
                    <span class="text-hospital-muted">· DNI {{ persona.dni }}</span>
                  </span>

                  <span class="block text-xs text-hospital-muted">
                    Menú {{ persona.menu }}
                  </span>

                  <span
                    class="text-xs"
                    :class="
                      persona.condition === 'Regular'
                        ? 'text-emerald-500'
                        : persona.condition === 'Excepción'
                          ? 'text-amber-500'
                          : 'text-hospital-muted'
                    "
                  >
                    {{ persona.condition || 'Sin calcular' }}
                  </span>
                </div>

                <div class="flex items-center gap-2">
                  <button
                    v-if="canReorder"
                    type="button"
                    :disabled="indice === 0"
                    class="text-hospital-accent disabled:opacity-30"
                    aria-label="Subir persona"
                    @click="emit('move', {
                      comida: item.meal,
                      indice,
                      direccion: -1
                    })"
                  >
                    ↑
                  </button>

                  <button
                    v-if="canReorder"
                    type="button"
                    :disabled="indice === item.people.length - 1"
                    class="text-hospital-accent disabled:opacity-30"
                    aria-label="Bajar persona"
                    @click="emit('move', {
                      comida: item.meal,
                      indice,
                      direccion: 1
                    })"
                  >
                    ↓
                  </button>

                  <button
                    type="button"
                    class="text-red-500"
                    @click="emit('remove', {
                      comida: item.meal,
                      indice
                    })"
                  >
                    Quitar
                  </button>
                </div>
              </div>
            </li>
          </ul>
        </details>
      </article>
    </div>

    <div
      v-if="totalAssignments > 0 && !editing"
      class="mt-5 flex flex-wrap justify-between gap-3 rounded-xl
             border border-hospital-border bg-hospital-primary p-4"
    >
      <span>
        Total por día:
        <strong>{{ totalAssignments }}</strong>
      </span>

      <span>
        Total del período:
        <strong>{{ totalAssignments * dates.length }}</strong>
      </span>
    </div>

    <div
      v-if="preview.length > 0 && !previewLoading"
      class="mt-4 flex flex-wrap gap-x-5 gap-y-2 text-xs text-hospital-muted"
    >
      <span class="flex items-center gap-2">
        <span class="size-2 rounded-full bg-emerald-500"></span>
        Regular: está dentro del cupo disponible.
      </span>

      <span class="flex items-center gap-2">
        <span class="size-2 rounded-full bg-amber-500"></span>
        Excepción: supera el cupo disponible.
      </span>
    </div>
  </section>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  editing: {
    type: Boolean,
    default: false
  },
  dates: {
    type: Array,
    default: () => []
  },
  meals: {
    type: Array,
    required: true
  },
  peopleByMeal: {
    type: Object,
    required: true
  },
  quotas: {
    type: Object,
    required: true
  },
  people: {
    type: Array,
    default: () => []
  },
  canReorder: {
    type: Boolean,
    default: true
  },
  preview: {
  type: Array,
  default: () => []
  },
  previewLoading: {
    type: Boolean,
    default: false
  },
  previewError: {
    type: String,
    default: ''
  },
})

const emit = defineEmits(['remove', 'move'])

const peopleByDni = computed(() =>
  new Map(
    props.people.map(persona => [
      String(persona.dni),
      persona
    ])
  )
)
const previewByPersonAndMeal = computed(() =>
  new Map(
    props.preview.map(solicitud => [
      `${solicitud.tipoComida}-${solicitud.dni}`,
      solicitud
    ])
  )
)
const mealSummaries = computed(() =>
  props.meals.map(meal => {
    const dnis = props.peopleByMeal[meal] || []
    const quota = Number(props.quotas[meal] || 0)
    const byMenu = {}

    const people = dnis.map(dni => {
      const person = peopleByDni.value.get(String(dni))
      const menu = person?.tipoMenu || 'Sin definir'
      const preview = previewByPersonAndMeal.value.get(`${meal}-${dni}`)

      byMenu[menu] = (byMenu[menu] || 0) + 1

      return {
        dni,
        name: preview?.nombre || person?.nombreCompleto || 'Persona no disponible',
        menu: preview?.tipoMenu || menu,
        condition: preview?.condicion || null
      }
    })

    const regular = people.filter(person => person.condition === 'Regular').length
    const exception = people.filter(person => person.condition === 'Excepción').length
    return {
      meal,
      quota,
      total: dnis.length,
      regular,
      exception,
      available: Math.max(quota - dnis.length, 0),
      byMenu,
      people
    }
  })
)

const totalAssignments = computed(() =>
  mealSummaries.value.reduce(
    (total, item) => total + item.total,
    0
  )
)

// Evita mostrar tarjetas vacías para comidas que todavía no fueron elegidas.
const mealSummariesWithPeople = computed(() =>
  mealSummaries.value.filter(item => item.total > 0)
)

function formatearFecha(fecha) {
  return new Intl.DateTimeFormat('es-AR', {
    weekday: 'short',
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    timeZone: 'UTC'
  }).format(new Date(`${fecha}T00:00:00Z`))
}
</script>

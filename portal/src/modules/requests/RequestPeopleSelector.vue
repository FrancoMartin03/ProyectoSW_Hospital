<template>
  <section
    class="rounded-2xl border border-hospital-border
           bg-hospital-secondary p-5"
  >
    <h2 class="mb-4 font-bold text-hospital-strong">
      Personas y comidas
    </h2>

    <p v-if="loading" class="text-sm text-hospital-muted">
      Cargando personas…
    </p>

    <p v-else-if="loadError" role="alert" class="text-sm text-red-500">
      {{ loadError }}
    </p>

    <div v-else class="space-y-5">
      <div class="flex flex-wrap gap-2">
        <button
          type="button"
          class="rounded-xl px-4 py-2"
          :class="
            pestanaActiva === 'sector'
              ? 'bg-hospital-accent text-hospital-on-accent'
              : 'border border-hospital-border'
          "
          @click="cambiarPestana('sector')"
        >
          Personal del sector
        </button>

        <button
          type="button"
          class="rounded-xl px-4 py-2"
          :class="
            pestanaActiva === 'residentes'
              ? 'bg-hospital-accent text-hospital-on-accent'
              : 'border border-hospital-border'
          "
          @click="cambiarPestana('residentes')"
        >
          Residentes
        </button>
      </div>

      <div>
        <label for="people-search" class="mb-2 block text-sm">
          Buscar por nombre o DNI
        </label>

        <input
          id="people-search"
          v-model.trim="busqueda"
          type="search"
          class="w-full rounded-xl border border-hospital-border
                 bg-hospital-primary px-3 py-2"
          placeholder="Escribí un nombre o DNI"
        >
      </div>

      <fieldset>
        <legend class="mb-2 text-sm font-semibold">
          Comidas para asignar
        </legend>

        <div class="flex flex-wrap gap-2">
          <label
            v-for="comida in meals"
            :key="comida"
            class="flex cursor-pointer items-center gap-2 rounded-xl
                   border border-hospital-border px-3 py-2"
          >
            <input
              v-model="comidasElegidas"
              type="checkbox"
              :value="comida"
            >
            {{ comida }}
          </label>

          <button
            type="button"
            class="rounded-xl border border-hospital-accent px-3 py-2
                   text-hospital-accent"
            @click="alternarTodasLasComidas"
          >
            {{
              estanTodasLasComidasSeleccionadas
                ? 'Quitar todas'
                : 'Todas las comidas'
            }}
          </button>
        </div>
      </fieldset>

      <div
        class="max-h-80 space-y-2 overflow-y-auto rounded-xl
               border border-hospital-border p-3"
      >
        <div
          v-if="personasFiltradas.length > 0"
          class="mb-3 flex flex-wrap items-center justify-between gap-2"
        >
          <span class="text-sm text-hospital-muted">
            {{ personasElegidas.length }} personas seleccionadas
          </span>

          <div class="flex flex-wrap gap-2">
            <button
              type="button"
              class="rounded-lg border border-hospital-border px-3 py-1.5
                     text-sm text-hospital-accent"
              @click="alternarPersonasVisibles"
            >
              {{ textoSeleccionVisible }}
            </button>

            <button
              v-if="personasElegidas.length > 0"
              type="button"
              class="rounded-lg border border-hospital-border px-3 py-1.5
                     text-sm text-hospital-muted"
              @click="personasElegidas = []"
            >
              Limpiar selección
            </button>
          </div>
        </div>

        <p
          v-if="personasFiltradas.length === 0"
          class="text-sm text-hospital-muted"
        >
          No hay personas para mostrar.
        </p>

        <label
          v-for="persona in personasFiltradas"
          v-else
          :key="persona.dni"
          class="flex cursor-pointer items-center gap-3 rounded-xl
                 border border-hospital-border bg-hospital-primary p-3"
        >
          <input
            v-model="personasElegidas"
            type="checkbox"
            :value="String(persona.dni)"
          >

          <span class="min-w-0">
            <strong class="block truncate text-hospital-strong">
              {{ persona.nombreCompleto }}
            </strong>

            <span class="block text-sm text-hospital-muted">
              DNI {{ persona.dni }} · Menú {{ persona.tipoMenu || 'Sin definir' }}
            </span>
          </span>
        </label>
      </div>

      <button
        type="button"
        :disabled="
          personasElegidas.length === 0 ||
          comidasElegidas.length === 0
        "
        class="w-full rounded-xl bg-hospital-accent px-4 py-3
               font-semibold text-hospital-on-accent disabled:opacity-50"
        @click="agregarSeleccion"
      >
        Agregar {{ personasElegidas.length }}
        {{ personasElegidas.length === 1 ? 'persona' : 'personas' }}
      </button>
    </div>

    <p
      v-if="error"
      role="alert"
      class="mt-3 text-sm text-red-500"
    >
      {{ error }}
    </p>

  </section>
</template>

<script setup>
import { computed, ref } from 'vue'

const props = defineProps({
  meals: {
    type: Array,
    required: true
  },
  sectorPeople: {
    type: Array,
    default: () => []
  },
  residents: {
    type: Array,
    default: () => []
  },
  loading: Boolean,
  loadError: {
    type: String,
    default: ''
  }
})

const emit = defineEmits([
  'add-people'
])

const pestanaActiva = ref('sector')
const busqueda = ref('')
const personasElegidas = ref([])
const comidasElegidas = ref([])
const error = ref('')

const personasDePestana = computed(() =>
  pestanaActiva.value === 'sector'
    ? props.sectorPeople
    : props.residents
)

const personasFiltradas = computed(() => {
  const termino = busqueda.value.trim().toLowerCase()

  if (!termino) return personasDePestana.value

  return personasDePestana.value.filter(persona =>
    persona.nombreCompleto?.toLowerCase().includes(termino) ||
    String(persona.dni).includes(termino)
  )
})

const estanTodasLasComidasSeleccionadas = computed(() =>
  props.meals.every(comida => comidasElegidas.value.includes(comida))
)

const estanTodasLasPersonasVisiblesSeleccionadas = computed(() =>
  personasFiltradas.value.length > 0 &&
  personasFiltradas.value.every(persona =>
    personasElegidas.value.includes(String(persona.dni))
  )
)

const textoSeleccionVisible = computed(() => {
  const hayBusqueda = busqueda.value.trim().length > 0

  if (estanTodasLasPersonasVisiblesSeleccionadas.value) {
    if (hayBusqueda) return 'Quitar resultados'

    return pestanaActiva.value === 'sector'
      ? 'Quitar todo el personal'
      : 'Quitar todos los residentes'
  }

  if (hayBusqueda) return 'Seleccionar resultados'

  return pestanaActiva.value === 'sector'
    ? 'Seleccionar todo el personal'
    : 'Seleccionar todos los residentes'
})

function cambiarPestana(pestana) {
  pestanaActiva.value = pestana
  busqueda.value = ''
}

function alternarTodasLasComidas() {
  comidasElegidas.value = estanTodasLasComidasSeleccionadas.value
    ? []
    : [...props.meals]
}

function alternarPersonasVisibles() {
  const visibles = personasFiltradas.value.map(persona =>
    String(persona.dni)
  )

  if (estanTodasLasPersonasVisiblesSeleccionadas.value) {
    personasElegidas.value = personasElegidas.value.filter(
      dni => !visibles.includes(dni)
    )
    return
  }

  personasElegidas.value = [
    ...new Set([...personasElegidas.value, ...visibles])
  ]
}

function agregarSeleccion() {
  error.value = ''

  if (personasElegidas.value.length === 0) {
    error.value = 'Seleccioná al menos una persona.'
    return
  }

  if (comidasElegidas.value.length === 0) {
    error.value = 'Seleccioná al menos una comida.'
    return
  }

  emit('add-people', {
    dnis: [...personasElegidas.value],
    comidas: [...comidasElegidas.value]
  })

  personasElegidas.value = []
  comidasElegidas.value = []
}

</script>


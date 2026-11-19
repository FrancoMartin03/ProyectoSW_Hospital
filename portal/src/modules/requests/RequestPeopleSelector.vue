<template>
  <section
    class="anim-rise rounded-2xl border border-hospital-border
           bg-hospital-secondary/90 backdrop-blur-md p-5 shadow-xl
           transition-all duration-300 hover:border-hospital-accent/30"
    style="--d: 140ms"
  >
    <div class="mb-4 flex items-center justify-between gap-3">
      <h2 class="font-bold text-hospital-strong m-0 flex items-center gap-2">
        <i class="bi bi-people-fill text-hospital-accent"></i>
        <span>Personas y comidas</span>
      </h2>

      <span
        v-if="!loading && !loadError"
        class="rounded-full border border-hospital-border bg-hospital-primary/80 px-3 py-1 text-xs font-semibold text-hospital-accent"
      >
        {{ personasFiltradas.length }} disponibles
      </span>
    </div>

    <p v-if="loading" class="text-sm text-hospital-muted flex items-center gap-2">
      <i class="bi bi-arrow-repeat animate-spin text-hospital-accent"></i>
      <span>Cargando personas…</span>
    </p>

    <p v-else-if="loadError" role="alert" class="text-sm text-red-500">
      {{ loadError }}
    </p>

    <div v-else class="space-y-5">
      <!-- Pestañas + Buscador en fila en pantallas grandes -->
      <div class="grid grid-cols-1 gap-4 lg:grid-cols-12 lg:items-end">
        <div class="lg:col-span-5">
          <span class="mb-2 block text-xs font-semibold uppercase tracking-wider text-hospital-subtle">
            Grupo
          </span>
          <div class="grid grid-cols-2 gap-2 rounded-xl border border-hospital-border bg-hospital-primary/70 p-1">
            <button
              type="button"
              class="btn-fx rounded-lg px-3 py-2 text-xs sm:text-sm font-semibold transition-all cursor-pointer flex items-center justify-center gap-2"
              :class="
                pestanaActiva === 'sector'
                  ? 'bg-hospital-accent text-hospital-on-accent shadow-sm'
                  : 'text-hospital-subtle hover:text-hospital-strong hover:bg-hospital-border/40'
              "
              @click="cambiarPestana('sector')"
            >
              <i class="bi bi-person-badge"></i>
              <span>Personal del sector</span>
            </button>

            <button
              type="button"
              class="btn-fx rounded-lg px-3 py-2 text-xs sm:text-sm font-semibold transition-all cursor-pointer flex items-center justify-center gap-2"
              :class="
                pestanaActiva === 'residentes'
                  ? 'bg-hospital-accent text-hospital-on-accent shadow-sm'
                  : 'text-hospital-subtle hover:text-hospital-strong hover:bg-hospital-border/40'
              "
              @click="cambiarPestana('residentes')"
            >
              <i class="bi bi-hospital"></i>
              <span>Residentes</span>
            </button>
          </div>
        </div>

        <div class="lg:col-span-7">
          <label for="people-search" class="mb-2 block text-xs font-semibold uppercase tracking-wider text-hospital-subtle">
            Buscar por nombre o DNI
          </label>

          <div class="relative">
            <i class="bi bi-search pointer-events-none absolute left-3.5 top-1/2 -translate-y-1/2 text-hospital-muted text-sm"></i>
            <input
              id="people-search"
              v-model.trim="busqueda"
              type="search"
              class="w-full rounded-xl border border-hospital-border
                     bg-hospital-primary pl-10 pr-3 py-2 text-sm text-hospital-strong
                     transition-all focus:border-hospital-accent focus:outline-none focus:ring-2 focus:ring-hospital-accent/20"
              placeholder="Escribí un nombre o DNI"
            >
          </div>
        </div>
      </div>

      <!-- Comidas para asignar con píldoras interactivas -->
      <fieldset class="rounded-xl border border-hospital-border/80 bg-hospital-primary/40 p-3.5">
        <legend class="px-1.5 text-xs font-semibold uppercase tracking-wider text-hospital-subtle">
          Comidas para asignar
        </legend>

        <div class="flex flex-wrap items-center gap-2">
          <label
            v-for="comida in meals"
            :key="comida"
            class="meal-pill group relative flex cursor-pointer select-none items-center gap-2.5 rounded-xl
                   border px-3.5 py-2 text-sm font-medium transition-all duration-200 active:scale-95"
            :class="
              comidasElegidas.includes(comida)
                ? 'border-hospital-accent bg-hospital-soft text-hospital-accent shadow-sm'
                : 'border-hospital-border bg-hospital-primary text-hospital-strong hover:border-hospital-accent/50'
            "
          >
            <input
              v-model="comidasElegidas"
              type="checkbox"
              :value="comida"
              class="sr-only"
            >
            <span
              class="custom-check flex h-4 w-4 shrink-0 items-center justify-center rounded-md border transition-all duration-200"
              :class="
                comidasElegidas.includes(comida)
                  ? 'check-checked border-hospital-accent bg-hospital-accent text-hospital-on-accent'
                  : 'border-hospital-border bg-hospital-secondary group-hover:border-hospital-accent/60'
              "
            >
              <i v-if="comidasElegidas.includes(comida)" class="bi bi-check-lg text-xs font-bold leading-none"></i>
            </span>
            <span>{{ comida }}</span>
          </label>

          <button
            type="button"
            class="btn-fx ml-auto rounded-xl border border-hospital-accent/60 bg-hospital-primary px-3.5 py-2
                   text-xs sm:text-sm font-semibold text-hospital-accent hover:bg-hospital-soft transition-all cursor-pointer"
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

      <!-- Lista de personas en grilla 2 columnas en desktop -->
      <div
        class="max-h-96 overflow-y-auto rounded-xl
               border border-hospital-border bg-hospital-primary/40 p-3.5"
      >
        <div
          v-if="personasFiltradas.length > 0"
          class="mb-3 flex flex-wrap items-center justify-between gap-2 border-b border-hospital-border/60 pb-2.5"
        >
          <span class="text-xs sm:text-sm font-medium text-hospital-subtle flex items-center gap-2">
            <span
              class="inline-flex h-5 min-w-5 items-center justify-center rounded-full px-1.5 text-xs font-bold transition-all"
              :class="personasElegidas.length > 0 ? 'bg-hospital-accent text-hospital-on-accent scale-105' : 'bg-hospital-border text-hospital-muted'"
            >
              {{ personasElegidas.length }}
            </span>
            <span>personas seleccionadas</span>
          </span>

          <div class="flex flex-wrap gap-2">
            <button
              type="button"
              class="btn-fx rounded-lg border border-hospital-border bg-hospital-primary px-3 py-1.5
                     text-xs font-semibold text-hospital-accent hover:border-hospital-accent/50 transition-all cursor-pointer"
              @click="alternarPersonasVisibles"
            >
              {{ textoSeleccionVisible }}
            </button>

            <Transition name="fade-scale">
              <button
                v-if="personasElegidas.length > 0"
                type="button"
                class="btn-fx rounded-lg border border-hospital-border bg-hospital-primary px-3 py-1.5
                       text-xs font-medium text-hospital-muted hover:text-red-400 hover:border-red-500/40 transition-all cursor-pointer"
                @click="personasElegidas = []"
              >
                Limpiar selección
              </button>
            </Transition>
          </div>
        </div>

        <p
          v-if="personasFiltradas.length === 0"
          class="py-6 text-center text-sm text-hospital-muted italic"
        >
          No hay personas para mostrar.
        </p>

        <TransitionGroup
          v-else
          tag="div"
          name="person-card"
          class="grid grid-cols-1 gap-2.5 md:grid-cols-2"
        >
          <label
            v-for="(persona, index) in personasFiltradas"
            :key="persona.dni"
            :style="{ '--i': Math.min(index, 12) }"
            class="person-item group relative flex cursor-pointer select-none items-center gap-3 rounded-xl
                   border p-3 transition-all duration-200 active:scale-[0.98]"
            :class="
              personasElegidas.includes(String(persona.dni))
                ? 'person-selected border-hospital-accent bg-hospital-soft/80 shadow-md'
                : 'border-hospital-border bg-hospital-primary hover:border-hospital-accent/50 hover:bg-hospital-primary/80'
            "
          >
            <input
              v-model="personasElegidas"
              type="checkbox"
              :value="String(persona.dni)"
              class="sr-only"
            >

            <!-- Checkbox visual animado -->
            <span
              class="custom-check flex h-5 w-5 shrink-0 items-center justify-center rounded-lg border transition-all duration-200"
              :class="
                personasElegidas.includes(String(persona.dni))
                  ? 'check-checked border-hospital-accent bg-hospital-accent text-hospital-on-accent shadow-sm'
                  : 'border-hospital-border bg-hospital-secondary group-hover:border-hospital-accent/60'
              "
            >
              <i
                v-if="personasElegidas.includes(String(persona.dni))"
                class="bi bi-check-lg text-xs font-extrabold leading-none"
              ></i>
            </span>

            <span class="min-w-0 flex-1">
              <strong
                class="block truncate text-sm font-semibold transition-colors"
                :class="
                  personasElegidas.includes(String(persona.dni))
                    ? 'text-hospital-accent'
                    : 'text-hospital-strong group-hover:text-hospital-accent'
                "
              >
                {{ persona.nombreCompleto }}
              </strong>

              <span class="mt-0.5 flex flex-wrap items-center gap-1.5 text-xs text-hospital-muted">
                <span class="font-mono">DNI {{ persona.dni }}</span>
                <span>·</span>
                <span class="rounded-md border border-hospital-border/80 bg-hospital-secondary/80 px-1.5 py-0.5 text-[11px] font-medium text-hospital-subtle">
                  Menú {{ persona.tipoMenu || 'Sin definir' }}
                </span>
              </span>
            </span>
          </label>
        </TransitionGroup>
      </div>

      <button
        type="button"
        :disabled="
          personasElegidas.length === 0 ||
          comidasElegidas.length === 0
        "
        class="btn-fx btn-shine relative overflow-hidden w-full rounded-xl bg-hospital-accent px-4 py-3
               text-sm font-bold text-hospital-on-accent shadow-lg transition-all
               hover:bg-hospital-accent-hover hover:shadow-hospital-accent/30 disabled:opacity-45 disabled:cursor-not-allowed cursor-pointer flex items-center justify-center gap-2"
        @click="agregarSeleccion"
      >
        <i class="bi bi-person-plus-fill"></i>
        <span>
          Agregar {{ personasElegidas.length }}
          {{ personasElegidas.length === 1 ? 'persona' : 'personas' }}
        </span>
      </button>
    </div>

    <Transition name="fade-scale">
      <p
        v-if="error"
        role="alert"
        class="mt-3 text-sm text-red-500"
      >
        {{ error }}
      </p>
    </Transition>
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

<style scoped>
@keyframes rise {
  from { opacity: 0; transform: translateY(16px) scale(0.985); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}
.anim-rise {
  animation: rise 0.55s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  animation-delay: var(--d, 0ms);
}

.check-checked {
  animation: checkPop 0.32s cubic-bezier(0.34, 1.56, 0.64, 1);
}
@keyframes checkPop {
  0%   { transform: scale(0.5) rotate(-15deg); }
  65%  { transform: scale(1.18) rotate(4deg); }
  100% { transform: scale(1) rotate(0); }
}

.person-item {
  transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.2s ease, background-color 0.2s ease, box-shadow 0.2s ease;
}
.person-item:hover {
  transform: translateY(-2px);
}
.person-selected {
  box-shadow: 0 4px 16px color-mix(in srgb, var(--accent) 16%, transparent);
}

.person-card-enter-active {
  animation: cardIn 0.38s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  animation-delay: calc(var(--i, 0) * 30ms);
}
.person-card-leave-active {
  display: none;
}
@keyframes cardIn {
  from { opacity: 0; transform: translateY(10px) scale(0.97); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}

.btn-fx {
  transition: transform 0.22s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s, background-color 0.2s, border-color 0.2s;
}
.btn-fx:hover:not(:disabled) { transform: translateY(-2px); }
.btn-fx:active:not(:disabled) { transform: scale(0.96); }

.btn-shine::before {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(120deg, transparent 30%, rgba(255, 255, 255, 0.4) 50%, transparent 70%);
  transform: translateX(-130%);
  transition: transform 0.7s ease;
  pointer-events: none;
}
.btn-shine:hover:not(:disabled)::before { transform: translateX(130%); }

.fade-scale-enter-active,
.fade-scale-leave-active {
  transition: opacity 0.22s ease, transform 0.22s ease;
}
.fade-scale-enter-from,
.fade-scale-leave-to {
  opacity: 0;
  transform: scale(0.95);
}

@media (prefers-reduced-motion: reduce) {
  .anim-rise, .check-checked, .person-card-enter-active { animation: none !important; }
  .person-item, .btn-fx, .fade-scale-enter-active, .fade-scale-leave-active { transition: none; }
  .person-item:hover, .btn-fx:hover:not(:disabled) { transform: none; }
  .btn-shine::before { display: none; }
}
</style>
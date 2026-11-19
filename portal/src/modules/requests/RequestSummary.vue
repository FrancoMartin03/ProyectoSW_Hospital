<template>
  <section
    class="anim-rise rounded-2xl border border-hospital-border
           bg-hospital-secondary/90 backdrop-blur-md p-6 shadow-xl
           transition-all duration-300 hover:border-hospital-accent/30"
    style="--d: 180ms"
  >
    <h2 class="text-lg font-bold text-hospital-strong flex items-center gap-2 m-0">
      <i class="bi bi-clipboard2-check text-hospital-accent"></i>
      <span>Resumen del pedido</span>
    </h2>

    <p class="mt-1.5 text-sm text-hospital-muted m-0">
      Revisá las fechas, personas, menús y condiciones antes de guardar.
    </p>

    <div class="mt-6">
      <div class="flex flex-wrap items-center justify-between gap-2">
        <h3 class="font-semibold text-hospital-strong text-base m-0">
          Fechas incluidas
        </h3>

        <span class="rounded-full border border-hospital-border bg-hospital-primary px-3 py-1 text-xs font-semibold text-hospital-accent">
          {{ dates.length }} {{ dates.length === 1 ? 'día' : 'días' }}
        </span>
      </div>

      <p
        v-if="dates.length === 0"
        class="mt-2.5 text-sm text-hospital-muted italic"
      >
        Todavía no seleccionaste fechas.
      </p>

      <TransitionGroup
        v-else
        tag="div"
        name="chip"
        class="mt-3 max-h-48 flex flex-wrap gap-2.5 overflow-y-auto rounded-xl
               border border-hospital-border bg-hospital-primary/40 p-3.5"
      >
        <div
          v-for="fecha in dates"
          :key="fecha"
          class="flex items-center justify-between gap-2
                 rounded-xl border border-hospital-border/80 bg-hospital-primary px-3.5 py-2 text-sm transition-all hover:border-hospital-accent/40"
        >
          <span class="font-semibold text-hospital-strong">
            {{ formatearFecha(fecha) }}
          </span>

          <span class="text-xs text-hospital-muted">
            · {{ totalAssignments }}
            {{ totalAssignments === 1 ? 'asignación' : 'asignaciones' }}
          </span>
        </div>
      </TransitionGroup>
    </div>

    <div class="mt-6 grid gap-4 sm:grid-cols-2 xl:grid-cols-1 2xl:grid-cols-2">
      <article
        v-for="item in mealSummaries"
        :key="item.meal"
        class="meal-card rounded-2xl border border-hospital-border
               bg-hospital-primary p-5 transition-all duration-200 hover:border-hospital-accent/40 hover:shadow-md"
      >
        <div class="flex items-start justify-between gap-3">
          <h3 class="text-base font-bold text-hospital-strong m-0">
            {{ item.meal }}
          </h3>

          <div class="text-right text-sm">
            <span class="block font-semibold text-hospital-strong">
              {{ item.total }}
              {{ item.total === 1 ? 'persona' : 'personas' }}
            </span>

            <span
              class="text-xs font-medium"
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

        <div class="mt-4 grid grid-cols-2 gap-3 text-sm">
          <div class="rounded-xl border border-emerald-700/50 bg-emerald-950/20 p-3">
            <span class="block text-xs text-hospital-muted">Regulares</span>
            <strong class="mt-0.5 block text-base text-emerald-500">{{ item.regular }}</strong>
          </div>

          <div class="rounded-xl border border-amber-700/50 bg-amber-950/20 p-3">
            <span class="block text-xs text-hospital-muted">Excepciones</span>
            <strong class="mt-0.5 block text-base text-amber-500">{{ item.exception }}</strong>
          </div>
        </div>

        <div class="mt-4">
          <h4 class="text-xs font-semibold uppercase tracking-wider text-hospital-muted m-0">
            Por tipo de menú
          </h4>

          <p
            v-if="Object.keys(item.byMenu).length === 0"
            class="mt-2 text-sm text-hospital-muted italic"
          >
            Sin personas asignadas.
          </p>

          <ul v-else class="mt-2 space-y-1.5 text-sm">
            <li
              v-for="(cantidad, menu) in item.byMenu"
              :key="menu"
              class="flex justify-between gap-3 rounded-lg bg-hospital-secondary/60 px-3 py-1.5"
            >
              <span>{{ menu }}</span>
              <strong class="text-hospital-strong">{{ cantidad }}</strong>
            </li>
          </ul>
        </div>

        <div v-if="item.people.length > 0" class="mt-4 pt-3 border-t border-hospital-border/60">
          <button
            type="button"
            class="btn-fx inline-flex items-center gap-1.5 rounded-xl border border-hospital-border bg-hospital-secondary/80 px-3.5 py-2 text-xs sm:text-sm font-semibold text-hospital-accent hover:border-hospital-accent/50 hover:bg-hospital-soft transition-all cursor-pointer"
            @click="abrirModalPersonas(item.meal)"
          >
            <i class="bi bi-people"></i>
            <span>Ver personas ({{ item.people.length }})</span>
          </button>
        </div>
      </article>
    </div>

    <div
      class="mt-6 flex flex-wrap justify-between gap-3 rounded-xl
             border border-hospital-border bg-hospital-primary p-4 text-base"
    >
      <span>
        Total por día:
        <strong class="text-hospital-accent">{{ totalAssignments }}</strong>
      </span>

      <span>
        Total del período:
        <strong class="text-hospital-accent">{{ totalAssignments * dates.length }}</strong>
      </span>
    </div>

    <p class="mt-3 text-xs sm:text-sm text-hospital-muted">
      Regular y Excepción son una estimación según el orden y los cupos actuales.
      La condición definitiva la calcula el servidor al guardar.
    </p>

    <Teleport to="body">
      <dialog
        ref="modalPersonas"
        class="modal-dialog m-auto w-[calc(100%_-_2rem)] max-w-2xl max-h-[85dvh]
               overflow-y-auto rounded-2xl border border-hospital-border
               bg-hospital-secondary p-0 text-hospital-text shadow-2xl"
        aria-labelledby="summary-people-modal-title"
        @cancel.prevent="cerrarModalPersonas"
      >
        <template v-if="comidaModalActiva">
          <header
            class="sticky top-0 z-10 flex items-center justify-between gap-4
                   border-b border-hospital-border bg-hospital-secondary/95 backdrop-blur-md p-5"
          >
            <div>
              <h3
                id="summary-people-modal-title"
                class="text-lg font-bold text-hospital-strong m-0"
              >
                {{ comidaModalActiva.meal }}
              </h3>

              <p class="mt-0.5 text-sm text-hospital-muted m-0">
                {{ comidaModalActiva.people.length }}
                {{ comidaModalActiva.people.length === 1 ? 'persona' : 'personas' }}
                · {{ comidaModalActiva.regular }} regulares · {{ comidaModalActiva.exception }} excepciones
              </p>
            </div>

            <button
              type="button"
              aria-label="Cerrar personas"
              class="close-btn rounded-xl border border-hospital-border bg-hospital-primary px-3 py-1.5 text-lg leading-none text-hospital-subtle hover:border-hospital-accent/50 hover:text-hospital-strong cursor-pointer"
              @click="cerrarModalPersonas"
            >
              ×
            </button>
          </header>

          <div class="p-5">
            <p
              v-if="comidaModalActiva.people.length === 0"
              class="py-6 text-center text-sm text-hospital-muted italic m-0"
            >
              Sin personas asignadas.
            </p>

            <TransitionGroup v-else tag="ul" name="summary-list" class="space-y-2.5 m-0 p-0 list-none">
              <li
                v-for="(persona, indice) in comidaModalActiva.people"
                :key="persona.dni"
                class="rounded-xl border border-hospital-border bg-hospital-primary p-3.5 text-sm transition-all hover:border-hospital-accent/40"
              >
                <div class="flex items-start justify-between gap-3">
                  <div class="min-w-0">
                    <span class="block font-semibold text-hospital-strong truncate">
                      {{ persona.name }}
                      <span class="font-mono text-xs font-normal text-hospital-muted">· DNI {{ persona.dni }}</span>
                    </span>

                    <span class="block text-xs text-hospital-muted mt-0.5">
                      Menú {{ persona.menu }}
                    </span>

                    <span
                      class="inline-block mt-1 text-xs font-semibold"
                      :class="
                        persona.condition === 'Regular'
                          ? 'text-emerald-500'
                          : 'text-amber-500'
                      "
                    >
                      {{ persona.condition }}
                    </span>
                  </div>

                  <div class="flex items-center gap-1.5 shrink-0">
                    <button
                      v-if="canReorder"
                      type="button"
                      :disabled="indice === 0"
                      class="icon-btn rounded-lg border border-hospital-border bg-hospital-secondary px-2.5 py-1.5 text-xs font-semibold text-hospital-accent disabled:opacity-30 cursor-pointer"
                      aria-label="Subir persona"
                      @click="emit('move', {
                        comida: comidaModalActiva.meal,
                        indice,
                        direccion: -1
                      })"
                    >
                      ↑
                    </button>

                    <button
                      v-if="canReorder"
                      type="button"
                      :disabled="indice === comidaModalActiva.people.length - 1"
                      class="icon-btn rounded-lg border border-hospital-border bg-hospital-secondary px-2.5 py-1.5 text-xs font-semibold text-hospital-accent disabled:opacity-30 cursor-pointer"
                      aria-label="Bajar persona"
                      @click="emit('move', {
                        comida: comidaModalActiva.meal,
                        indice,
                        direccion: 1
                      })"
                    >
                      ↓
                    </button>

                    <button
                      type="button"
                      class="icon-btn rounded-lg border border-red-900/40 bg-hospital-secondary px-2.5 py-1.5 text-xs font-semibold text-red-500 hover:bg-red-950/30 cursor-pointer"
                      @click="emit('remove', {
                        comida: comidaModalActiva.meal,
                        indice
                      })"
                    >
                      Quitar
                    </button>
                  </div>
                </div>
              </li>
            </TransitionGroup>
          </div>
        </template>
      </dialog>
    </Teleport>
  </section>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue'

const props = defineProps({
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
  }
})

const emit = defineEmits(['remove', 'move'])

const modalPersonas = ref(null)
const comidaSeleccionada = ref('')

const peopleByDni = computed(() =>
  new Map(
    props.people.map(persona => [
      String(persona.dni),
      persona
    ])
  )
)

const mealSummaries = computed(() =>
  props.meals.map(meal => {
    const dnis = props.peopleByMeal[meal] || []
    const quota = Number(props.quotas[meal] || 0)
    const byMenu = {}

    const people = dnis.map((dni, index) => {
      const person = peopleByDni.value.get(String(dni))
      const menu = person?.tipoMenu || 'Sin definir'

      byMenu[menu] = (byMenu[menu] || 0) + 1

      return {
        dni,
        name: person?.nombreCompleto || 'Persona no disponible',
        menu,
        condition: index < quota ? 'Regular' : 'Excepción'
      }
    })

    return {
      meal,
      quota,
      total: dnis.length,
      regular: Math.min(dnis.length, quota),
      exception: Math.max(dnis.length - quota, 0),
      available: Math.max(quota - dnis.length, 0),
      byMenu,
      people
    }
  })
)

const comidaModalActiva = computed(() =>
  mealSummaries.value.find(item => item.meal === comidaSeleccionada.value) || null
)

watch(comidaModalActiva, async (actual) => {
  if (actual) {
    document.documentElement.style.overflow = 'hidden'
    document.body.style.overflow = 'hidden'
    await nextTick()
    if (modalPersonas.value && !modalPersonas.value.open) {
      modalPersonas.value.showModal()
    }
  } else {
    document.documentElement.style.overflow = ''
    document.body.style.overflow = ''
    modalPersonas.value?.close()
  }
})

function abrirModalPersonas(meal) {
  comidaSeleccionada.value = meal
}

function cerrarModalPersonas() {
  comidaSeleccionada.value = ''
}

const totalAssignments = computed(() =>
  mealSummaries.value.reduce(
    (total, item) => total + item.total,
    0
  )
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

onBeforeUnmount(() => {
  document.documentElement.style.overflow = ''
  document.body.style.overflow = ''
  modalPersonas.value?.close()
})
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

.meal-card {
  transition: transform 0.22s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.2s ease, box-shadow 0.2s ease;
}
.meal-card:hover {
  transform: translateY(-2px);
}

.btn-fx {
  transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1), background-color 0.2s, border-color 0.2s;
}
.btn-fx:hover:not(:disabled) { transform: translateY(-1px); }
.btn-fx:active:not(:disabled) { transform: scale(0.96); }

.icon-btn {
  transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1), background-color 0.2s;
}
.icon-btn:hover:not(:disabled) { transform: scale(1.08); }
.icon-btn:active:not(:disabled) { transform: scale(0.9); }

.modal-dialog[open] {
  animation: dialogPop 0.28s cubic-bezier(0.22, 1, 0.36, 1);
}
@keyframes dialogPop {
  from { opacity: 0; transform: translateY(14px) scale(0.96); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}

dialog::backdrop {
  background: rgb(0 0 0 / 65%);
  backdrop-filter: blur(4px);
}

.close-btn {
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), border-color 0.2s, color 0.2s;
}
.close-btn:hover { transform: rotate(90deg) scale(1.06); }
.close-btn:active { transform: scale(0.92); }

.summary-list-move,
.summary-list-enter-active,
.summary-list-leave-active {
  transition: all 0.32s cubic-bezier(0.22, 1, 0.36, 1);
}
.summary-list-enter-from,
.summary-list-leave-to {
  opacity: 0;
  transform: translateX(-12px);
}

.chip-enter-active,
.chip-leave-active {
  transition: all 0.25s ease;
}
.chip-enter-from,
.chip-leave-to {
  opacity: 0;
  transform: scale(0.9);
}

@media (prefers-reduced-motion: reduce) {
  .anim-rise, .modal-dialog[open] { animation: none !important; }
  .meal-card, .btn-fx, .icon-btn, .close-btn, .summary-list-move, .summary-list-enter-active, .summary-list-leave-active,
  .chip-enter-active, .chip-leave-active { transition: none; }
  .meal-card:hover, .btn-fx:hover:not(:disabled), .icon-btn:hover:not(:disabled), .close-btn:hover { transform: none; }
}
</style>
<template>
  <div
    @mousemove="handleMouseMove"
    class="space-y-6 p-4 text-hospital-text md:p-6 relative min-h-full overflow-x-clip"
  >
    <!-- FONDO INTERACTIVO -->
    <div class="absolute inset-0 app-grid pointer-events-none z-0"></div>
    <div
      class="pointer-events-none fixed inset-0 transition-opacity duration-300 z-0"
      :style="{
        background: `radial-gradient(600px circle at ${mouseX}px ${mouseY}px, var(--spotlight), transparent 40%)`
      }"
    ></div>
    <div class="absolute top-10 left-10 w-72 h-72 bg-hospital-accent/10 rounded-full blur-[100px] pointer-events-none animate-float-slow z-0"></div>
    <div class="absolute bottom-10 right-10 w-96 h-96 bg-hospital-border/40 rounded-full blur-[120px] pointer-events-none animate-float-reverse z-0"></div>

    <div class="relative z-10 space-y-6">
      <!-- ENCABEZADO -->
      <header
        class="anim-rise rounded-2xl border border-hospital-border bg-hospital-secondary/90 backdrop-blur-md p-5 shadow-xl
               flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 transition-all duration-300 hover:border-hospital-accent/30"
        style="--d: 0ms"
      >
        <div class="flex items-center gap-3">
          <span
            class="flex size-10 items-center justify-center rounded-xl
                   bg-hospital-soft text-xl text-hospital-accent"
          >
            <i :class="editando ? 'bi bi-pencil-square' : 'bi bi-plus-square'"></i>
          </span>

          <div>
          <h1 class="text-xl font-bold text-hospital-strong m-0 tracking-tight">
            {{ editando ? 'Modificar pedido' : 'Crear pedido' }}
          </h1>

          <p class="mt-1 text-sm text-hospital-muted m-0">
            {{
              editando
                ? `Pedido n.º ${requestId} · modificá las personas y sus comidas.`
                : 'Seleccioná las fechas y las personas del pedido.'
            }}
          </p>
          </div>
        </div>

        <RouterLink
          :to="{ name: 'requests' }"
          class="btn-fx self-start sm:self-auto inline-flex items-center gap-2 rounded-xl border border-hospital-border bg-hospital-primary px-3.5 py-2 text-xs sm:text-sm font-medium text-hospital-subtle hover:text-hospital-strong hover:border-hospital-accent/50 no-underline transition-all"
        >
          <i class="bi bi-arrow-left"></i>
          <span>Volver a pedidos</span>
        </RouterLink>
      </header>

      <p v-if="cargandoFormulario" class="text-sm text-hospital-muted flex items-center gap-2">
        <i class="bi bi-arrow-repeat animate-spin text-hospital-accent"></i>
        <span>Cargando pedido…</span>
      </p>

      <p
        v-else-if="errorFormulario"
        role="alert"
        class="rounded-xl border border-red-600/60 bg-red-950/20 p-4 text-sm text-red-500"
      >
        {{ errorFormulario }}
      </p>

      <!-- LAYOUT DE 2 COLUMNAS EN PANTALLAS ANCHAS -->
      <div v-else class="grid grid-cols-1 gap-6 xl:grid-cols-12 xl:items-start">
        <!-- COLUMNA PRINCIPAL (Fechas + Calendario + Selector de Personas) -->
        <div class="space-y-6 xl:col-span-7">
          <section
            v-if="!editando"
            class="anim-rise rounded-2xl border border-hospital-border
                   bg-hospital-secondary/90 backdrop-blur-md p-5 shadow-xl transition-all duration-300 hover:border-hospital-accent/30"
            style="--d: 70ms"
          >
            <h2 class="mb-4 font-bold text-hospital-strong flex items-center gap-2">
              <i class="bi bi-calendar-range text-hospital-accent"></i>
              <span>Fechas</span>
            </h2>

            <div class="grid gap-4 sm:grid-cols-2">
              <div>
                  <label for="request-periodicity" class="mb-2 block text-xs font-semibold uppercase tracking-wider text-hospital-subtle">
                    Período
                  </label>

                  <div class="relative">
                    <select
                      id="request-periodicity"
                      v-model="formulario.periodicidad"
                      class="w-full appearance-none cursor-pointer rounded-xl
                             border border-hospital-border bg-hospital-primary
                             py-2 pl-3 pr-11 text-sm text-hospital-strong
                             transition-all focus:border-hospital-accent
                             focus:outline-none focus:ring-2
                             focus:ring-hospital-accent/20"
                    >
                      <option value="Diario">Un día</option>
                      <option value="Semanal">Una semana</option>
                      <option value="Mensual">Un mes</option>
                    </select>

                    <i
                      class="bi bi-chevron-down pointer-events-none absolute
                             right-4 top-1/2 -translate-y-1/2
                             text-xs text-hospital-muted"
                      aria-hidden="true"
                    ></i>
                  </div>
              </div>

              <div>
                  <label for="request-period" class="mb-2 block text-xs font-semibold uppercase tracking-wider text-hospital-subtle">
                    {{ etiquetaPeriodo }}
                  </label>

                  <div class="relative">
                    <button
                      type="button"
                      :disabled="cargandoConfiguracion || !horarioCorte"
                      class="flex w-full cursor-pointer items-center justify-between
                             rounded-xl border border-hospital-border
                             bg-hospital-primary px-3 py-2 text-left text-sm
                             text-hospital-strong transition-all
                             focus:border-hospital-accent focus:outline-none
                             focus:ring-2 focus:ring-hospital-accent/20
                             disabled:cursor-not-allowed disabled:opacity-50"
                      :aria-label="etiquetaPeriodo"
                      @click="abrirCalendario(periodoInput)"
                    >
                      <span>{{ descripcionPeriodo || 'Elegir fecha' }}</span>
                      <i class="bi bi-calendar3" aria-hidden="true"></i>
                    </button>

                    <input
                      ref="periodoInput"
                      id="request-period"
                      v-model="selectorPeriodo"
                      :type="tipoSelectorPeriodo"
                      tabindex="-1"
                      :min="minimoSelectorPeriodo"
                      :disabled="cargandoConfiguracion || !horarioCorte"
                      class="pointer-events-none absolute inset-0 size-full opacity-0"
                      aria-hidden="true"
                      @change="aplicarSelectorPeriodo"
                    >
                  </div>
              </div>
            </div>
          </section>

          <div
            v-if="cargandoConfiguracion"
            class="rounded-xl border border-hospital-border p-4 text-sm text-hospital-muted flex items-center gap-2"
          >
            <i class="bi bi-arrow-repeat animate-spin text-hospital-accent"></i>
            <span>Consultando el horario de corte…</span>
          </div>

          <div
            v-else-if="errorConfiguracion"
            role="alert"
            class="rounded-xl border border-red-600/60 p-4 text-sm text-red-500"
          >
            {{ errorConfiguracion }}
          </div>

          <div
            v-else-if="editando"
            class="anim-rise rounded-2xl border border-hospital-border
                   bg-hospital-secondary/90 p-5 shadow-xl backdrop-blur-md"
            style="--d: 70ms"
          >
            <div class="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
              <div class="flex items-center gap-3">
                <span
                  class="flex size-11 items-center justify-center rounded-xl
                         bg-hospital-soft text-xl text-hospital-accent"
                >
                  <i class="bi bi-calendar-event" aria-hidden="true"></i>
                </span>

                <div>
                  <span class="text-xs font-semibold uppercase tracking-wider text-hospital-muted">
                    Pedido del día
                  </span>
                  <p class="font-bold text-hospital-strong">
                    {{ formatoLargo(formulario.desde) }}
                  </p>
                </div>
              </div>

              <span
                class="rounded-xl border px-3 py-2 text-sm"
                :class="corteEdicionVencido
                  ? 'border-red-600/50 bg-red-950/20 text-red-500'
                  : 'border-hospital-border bg-hospital-soft text-hospital-muted'"
              >
                {{
                  corteEdicionVencido
                    ? 'La edición ya cerró'
                    : `Podés modificarlo hasta las ${horarioCorte} del día anterior`
                }}
              </span>
            </div>

            <p class="mt-3 text-sm text-hospital-muted">
              La fecha es fija. Para usar otro día, creá un pedido nuevo.
            </p>
          </div>

          <div
            v-else
            class="anim-rise rounded-xl border border-hospital-border bg-hospital-soft/80 backdrop-blur-sm p-4
                   text-sm text-hospital-muted flex items-start gap-2.5"
            style="--d: 110ms"
          >
            <i class="bi bi-clock-history text-hospital-accent mt-0.5"></i>
            <div>
              Podés crear o modificar pedidos hasta las
              <strong class="text-hospital-strong">{{ horarioCorte }}</strong>
              del día anterior.

              <span class="mt-1 block">
                {{ mensajePrimerPeriodo }}
              </span>
            </div>
          </div>

          <RequestCalendar
            v-if="!editando"
            :from="formulario.desde"
            :to="formulario.hasta"
            :min-date="fechaMinimaSeleccionPeriodo"
            :periodicity="formulario.periodicidad"
            v-model:excluded="formulario.excluir_fechas"
            :occupied="fechasOcupadas"
            @select-date="seleccionarPeriodoDesdeCalendario"
          />

          <p
            v-if="cargandoFechas"
            role="status"
            class="text-sm text-hospital-muted flex items-center gap-2"
          >
            <i class="bi bi-arrow-repeat animate-spin text-hospital-accent"></i>
            <span>Consultando fechas ocupadas…</span>
          </p>

          <div
            v-else-if="errorFechas"
            role="alert"
            class="flex flex-wrap items-center gap-3 text-sm text-red-500"
          >
            <span>{{ errorFechas }}</span>

            <button
              type="button"
              class="font-semibold underline cursor-pointer"
              @click="cargarFechasOcupadas"
            >
              Reintentar
            </button>
          </div>

          <Transition name="fade-slide">
            <div
              v-if="hayFechasOcupadas"
              role="alert"
              class="rounded-xl border border-red-600/60 bg-red-950/20 p-4 text-sm text-red-500"
            >
              <p class="font-semibold">
                El período incluye fechas que ya tienen un pedido.
              </p>

              <p class="mt-1">
                Excluí esas fechas desde el calendario o editá los pedidos
                que ya están cargados.
              </p>

              <ul class="mt-3 grid gap-2 sm:grid-cols-2">
                <li
                  v-for="pedido in fechasOcupadasPendientes"
                  :key="pedido.request_id"
                >
                  <RouterLink
                    :to="{
                      name: 'request-edit',
                      params: { id: pedido.request_id }
                    }"
                    class="flex items-center justify-between gap-3 rounded-xl
                           border border-red-600/40 bg-hospital-primary px-3 py-2
                           text-hospital-strong transition-colors
                           hover:border-red-500"
                  >
                    <span>
                      <span class="block text-xs text-hospital-muted">Pedido del</span>
                      <strong>{{ formatoCorto(pedido.fecha) }}</strong>
                    </span>

                    <span class="flex items-center gap-1 text-sm text-hospital-accent">
                      Modificar personas y comidas
                      <i class="bi bi-chevron-right" aria-hidden="true"></i>
                    </span>
                  </RouterLink>
                </li>
              </ul>
            </div>
          </Transition>

          <p
            v-if="cargandoCupos"
            role="status"
            class="text-sm text-hospital-muted flex items-center gap-2"
          >
            <i class="bi bi-arrow-repeat animate-spin text-hospital-accent"></i>
            <span>Cargando cupos…</span>
          </p>

          <div
            v-else-if="errorCupos"
            role="alert"
            class="flex flex-wrap items-center gap-3 text-sm text-red-500"
          >
            <span>{{ errorCupos }}</span>

            <button
              type="button"
              class="font-semibold underline cursor-pointer"
              @click="cargarCupos"
            >
              Reintentar
            </button>
          </div>

          <RequestPeopleSelector
            v-if="!cargandoCupos"
            :meals="comidas"
            :sector-people="personalSector"
            :residents="residentes"
            :loading="cargandoPersonas"
            :load-error="errorPersonas"
            @add-people="agregarPersonas"
          />
        </div>

        <!-- COLUMNA LATERAL STICKY (Resumen + Confirmación) -->
        <div class="space-y-6 xl:col-span-5 xl:sticky xl:top-4">
          <RequestSummary
            :editing="editando"
            :dates="fechasSeleccionadas"
            :meals="comidas"
            :people-by-meal="personasPorComida"
            :quotas="cuposPorComida"
            :people="personasDisponibles"
            :can-reorder="!editando"
            :preview="solicitudesPreview"
            :preview-loading="cargandoPreview"
            :preview-error="errorPreview"
            @remove="quitarPersona"
            @move="moverPersona"
          />

          <section
            class="anim-rise rounded-2xl border border-hospital-border
                   bg-hospital-secondary/90 backdrop-blur-md p-5 shadow-xl
                   transition-all duration-300 hover:border-hospital-accent/30"
            style="--d: 220ms"
          >
            <h2 class="font-bold text-hospital-strong flex items-center gap-2">
              <i class="bi bi-check2-circle text-hospital-accent"></i>
              <span>{{ editando ? 'Guardar cambios' : 'Confirmar pedido' }}</span>
            </h2>

            <p
              v-if="errorGuardado"
              role="alert"
              class="mt-3 text-sm text-red-500"
            >
              {{ errorGuardado }}
            </p>

            <ul
              v-if="conflictosGuardado.length > 0"
              class="mt-3 space-y-2 text-sm text-red-500"
            >
              <li
                v-for="conflicto in conflictosGuardado"
                :key="`${conflicto.fecha}-${conflicto.request_id}`"
              >
                {{ formatoCorto(conflicto.fecha) }} ya tiene un pedido.

                <RouterLink
                  v-if="conflicto.request_id"
                  :to="{
                    name: 'request-edit',
                    params: { id: conflicto.request_id }
                  }"
                  class="font-semibold underline"
                >
                  Editar pedido #{{ conflicto.request_id }}
                </RouterLink>
              </li>
            </ul>

            <ul
              v-if="Object.keys(erroresCampos).length > 0"
              role="alert"
              class="mt-2 list-disc space-y-1 pl-5 text-sm text-red-500"
            >
              <li
                v-for="(mensaje, campo) in erroresCampos"
                :key="campo"
              >
                {{ mensaje }}
              </li>
            </ul>

            <button
              type="button"
              :disabled="guardando || cargandoFechas || cargandoCupos
                || cargandoPreview
                || rangoInvalido || totalPersonas === 0
                || fechasSeleccionadas.length === 0
                || hayFechasOcupadas || cargandoConfiguracion
                || !horarioCorte || corteEdicionVencido"
              class="btn-fx btn-shine relative overflow-hidden mt-5 w-full rounded-xl bg-hospital-accent
                     px-4 py-3 font-bold text-hospital-on-accent shadow-lg transition-all
                     hover:bg-hospital-accent-hover hover:shadow-hospital-accent/30 disabled:opacity-45 disabled:cursor-not-allowed cursor-pointer flex items-center justify-center gap-2"
              @click="guardarPedido"
            >
              <i v-if="guardando" class="bi bi-arrow-repeat animate-spin"></i>
              <i v-else class="bi bi-check-lg"></i>
              <span>
                {{
                  guardando
                    ? 'Guardando…'
                    : editando
                      ? 'Guardar cambios'
                      : 'Crear pedido'
                }}
              </span>
            </button>
          </section>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { useRequestStore } from '../../stores/requestStore'
import { requestService } from '../../services/requestService'
import { useRouter } from 'vue-router'
import RequestPeopleSelector from './RequestPeopleSelector.vue'
import RequestCalendar from './RequestCalendar.vue'
import RequestSummary from './RequestSummary.vue'
import { quotaService } from '../../services/quotaService'
import { personnelService } from '../../services/personnelService'
import { useAuthStore } from '../../stores/authStore'
import { generalSettingsService } from '../../services/generalSettingsService'
import {
  aDate,
  aIso,
  formatoCorto,
  formatoLargo,
  primeraFechaPedidoPermitida,
  sumarDias,
  vencioCortePedido
} from '../../utils/fechas'

const props = defineProps({
  requestId: {
    type: Number,
    default: null
  }
})

const editando = computed(() =>
  Number.isInteger(props.requestId)
)
const authStore = useAuthStore()
const requestStore = useRequestStore()
const router = useRouter()
const periodoInput = ref(null)
const selectorPeriodo = ref('')

// Abre el calendario nativo al presionar cualquier parte del campo.
function abrirCalendario(input) {
  if (!input || input.disabled) return

  if (typeof input.showPicker === 'function') {
    input.showPicker()
  } else {
    input.focus()
  }
}

const mouseX = ref(0)
const mouseY = ref(0)
const handleMouseMove = (e) => {
  mouseX.value = e.clientX
  mouseY.value = e.clientY
}

const comidas = [
  'Desayuno',
  'Almuerzo',
  'Merienda',
  'Cena'
]

const formulario = reactive({
  periodicidad: 'Diario',
  desde: '',
  hasta: '',
  excluir_fechas: []
})

const tipoSelectorPeriodo = 'date'

const etiquetaPeriodo = computed(() => ({
  Diario: 'Día del pedido',
  Semanal: 'Semana del pedido',
  Mensual: 'Mes del pedido'
})[formulario.periodicidad])

function finPeriodoMensual(valor) {
  const inicio = aDate(valor)
  const primerDiaMesSiguiente = new Date(
    inicio.getFullYear(),
    inicio.getMonth() + 1,
    1
  )
  const ultimoDiaMesSiguiente = new Date(
    inicio.getFullYear(),
    inicio.getMonth() + 2,
    0
  ).getDate()
  const mismoDiaMesSiguiente = new Date(
    primerDiaMesSiguiente.getFullYear(),
    primerDiaMesSiguiente.getMonth(),
    Math.min(inicio.getDate(), ultimoDiaMesSiguiente)
  )

  mismoDiaMesSiguiente.setDate(mismoDiaMesSiguiente.getDate() - 1)
  return aIso(mismoDiaMesSiguiente)
}

const personasPorComida = reactive(
  Object.fromEntries(
    comidas.map(comida => [comida, []])
  )
)

const ordenOriginalPorComida = Object.fromEntries(
  comidas.map(comida => [comida, []])
)

const cuposPorComida = reactive(
  Object.fromEntries(
    comidas.map(comida => [comida, 0])
  )
)

const cargandoCupos = ref(false)
const errorCupos = ref('')

// Estado de la previsualización oficial calculada por la API.
const solicitudesPreview = ref([])
const cargandoPreview = ref(false)
const errorPreview = ref('')
// Permite ignorar una respuesta antigua si el formulario cambió mientras llegaba.
let consultaPreviewVersion = 0

const cargandoFormulario = ref(false)
const errorFormulario = ref('')

const guardando = ref(false)
const errorGuardado = ref('')
const conflictosGuardado = ref([])

const fechasOcupadas = ref([])
const cargandoFechas = ref(false)
const errorFechas = ref('')

const personalSector = ref([])
const residentes = ref([])
const cargandoPersonas = ref(false)
const errorPersonas = ref('')

const horarioCorte = ref('')
const cargandoConfiguracion = ref(false)
const errorConfiguracion = ref('')
const ahora = ref(new Date())
let reloj = null
let consultaFechasVersion = 0

const detalle = computed(() =>
  comidas
    .filter(comida => personasPorComida[comida].length > 0)
    .map(comida => ({
      tipoComida: comida,
      personas: [...personasPorComida[comida]]
    }))
)

const totalPersonas = computed(() =>
  comidas.reduce(
    (total, comida) =>
      total + personasPorComida[comida].length,
    0
  )
)
const erroresCampos = ref({})
const rangoInvalido = computed(() => {
  if (editando.value) return false
  if (!formulario.desde || !formulario.hasta) return false

  return formulario.hasta < formulario.desde
})

const fechasOcupadasPendientes = computed(() =>
  fechasOcupadas.value.filter(
    pedido => !formulario.excluir_fechas.includes(pedido.fecha)
  )
)

const hayFechasOcupadas = computed(() =>
  fechasOcupadasPendientes.value.length > 0
)

const fechaMinimaPermitida = computed(() =>
  horarioCorte.value
    ? primeraFechaPedidoPermitida(horarioCorte.value, ahora.value)
    : ''
)

const minimoSelectorPeriodo = computed(() => {
  const minima = fechaMinimaPermitida.value
  if (!minima) return ''
  return minima
})

const fechaMinimaSeleccionPeriodo = computed(() => minimoSelectorPeriodo.value)

const mensajePrimerPeriodo = computed(() => {
  const fecha = fechaMinimaSeleccionPeriodo.value
  if (!fecha) return ''

  if (formulario.periodicidad === 'Semanal') {
    return `El primer período semanal disponible comienza el ${formatoLargo(fecha)}.`
  }

  if (formulario.periodicidad === 'Mensual') {
    return `El primer período mensual disponible comienza el ${formatoLargo(fecha)}.`
  }

  return `La primera fecha que podés elegir es el ${formatoLargo(fecha)}.`
})

const descripcionPeriodo = computed(() => {
  if (!formulario.desde) return ''

  if (formulario.periodicidad === 'Diario') {
    return formatoLargo(formulario.desde)
  }

  if (formulario.periodicidad === 'Semanal') {
    return `${formatoCorto(formulario.desde)} al ${formatoCorto(formulario.hasta)}`
  }

  return `${formatoCorto(formulario.desde)} al ${formatoCorto(formulario.hasta)}`
})

function seleccionarPeriodo(valor) {
  if (!valor) return

  let desde
  let hasta

  if (formulario.periodicidad === 'Mensual') {
    desde = valor
    hasta = finPeriodoMensual(valor)
  } else if (formulario.periodicidad === 'Semanal') {
    desde = valor
    hasta = sumarDias(desde, 6)
  } else {
    desde = valor
    hasta = valor
  }

  if (desde < fechaMinimaPermitida.value) return

  formulario.desde = desde
  formulario.hasta = hasta
  formulario.excluir_fechas = formulario.excluir_fechas.filter(
    fecha => fecha >= desde && fecha <= hasta
  )
}

function aplicarSelectorPeriodo() {
  seleccionarPeriodo(selectorPeriodo.value)
}

function seleccionarPeriodoDesdeCalendario(fecha) {
  selectorPeriodo.value = fecha
  seleccionarPeriodo(selectorPeriodo.value)
}

const corteEdicionVencido = computed(() =>
  editando.value &&
  formulario.desde &&
  horarioCorte.value &&
  vencioCortePedido(formulario.desde, horarioCorte.value, ahora.value)
)

const personasDisponibles = computed(() => [
  ...personalSector.value,
  ...residentes.value
])

const fechasSeleccionadas = computed(() => {
  if (!formulario.desde) return []
  if (editando.value) return [formulario.desde]

  const hasta = formulario.hasta || formulario.desde
  const inicio = new Date(`${formulario.desde}T00:00:00Z`)
  const fin = new Date(`${hasta}T00:00:00Z`)

  if (fin < inicio) return []

  const excluidas = new Set(formulario.excluir_fechas)
  const fechas = []

  for (
    let actual = inicio;
    actual <= fin;
    actual = new Date(actual.getTime() + 86400000)
  ) {
    const fecha = actual.toISOString().slice(0, 10)

    if (!excluidas.has(fecha)) fechas.push(fecha)
  }

  return fechas
})

async function cargarPrevisualizacion() {
  // Marca esta llamada como la consulta más reciente.
  const version = ++consultaPreviewVersion

  // Evita consultar mientras falten los datos mínimos del formulario.
  if (
    !formulario.desde ||
    detalle.value.length === 0 ||
    rangoInvalido.value
  ) {
    solicitudesPreview.value = []
    errorPreview.value = ''
    cargandoPreview.value = false
    return
  }

  cargandoPreview.value = true
  errorPreview.value = ''

  try {
    // Solicita al backend las condiciones sin guardar el pedido.
    const resultado = await requestService.previewRequest(
      {
        periodicidad: formulario.periodicidad,
        desde: formulario.desde,
        hasta: formulario.hasta || null,
        excluir_fechas: [...formulario.excluir_fechas],
        detalle: detalle.value
      },
      editando.value ? props.requestId : null
    )

    // Una respuesta anterior no debe pisar una selección más reciente.
    if (version !== consultaPreviewVersion) return

    solicitudesPreview.value = resultado.solicitudes || []
  } catch (error) {
    if (version !== consultaPreviewVersion) return

    // Al editar, mantenemos las condiciones guardadas del pedido si una
    // actualización momentánea de la previsualización no puede completarse.
    if (!editando.value) solicitudesPreview.value = []
    errorPreview.value =
      error.response?.data?.error ||
      'No se pudieron calcular las condiciones.'
  } finally {
    if (version === consultaPreviewVersion) {
      cargandoPreview.value = false
    }
  }
}

async function cargarPedidoParaEditar() {
  if (!editando.value) return

  cargandoFormulario.value = true
  errorFormulario.value = ''

  try {
    const pedidoDetalle = await requestStore.fetchRequest(
      props.requestId
    )

    formulario.desde = pedidoDetalle.pedido.fecha
    solicitudesPreview.value = pedidoDetalle.solicitudes.map((solicitud) => ({
      dni: solicitud.dni,
      nombre: solicitud.nombre,
      tipoComida: solicitud.tipoComida,
      tipoMenu: solicitud.tipoMenu,
      condicion: solicitud.condicion
    }))

    for (const solicitud of pedidoDetalle.solicitudes) {
      const lista = personasPorComida[solicitud.tipoComida]

      if (lista && !lista.includes(solicitud.dni)) {
        lista.push(solicitud.dni)
        ordenOriginalPorComida[solicitud.tipoComida].push(solicitud.dni)
      }
    }
  } catch (error) {
    errorFormulario.value =
      error.response?.data?.error ||
      'No se pudo cargar el pedido.'
  } finally {
    cargandoFormulario.value = false
  }
}

async function cargarConfiguracion() {
  cargandoConfiguracion.value = true
  errorConfiguracion.value = ''

  try {
    const configuracion = await generalSettingsService.getConfiguration()
    horarioCorte.value = configuracion.horario_corte
  } catch (error) {
    horarioCorte.value = ''
    errorConfiguracion.value =
      error.response?.data?.error ||
      'No se pudo consultar el horario de corte.'
  } finally {
    cargandoConfiguracion.value = false
  }
}

async function guardarPedido() {
  errorGuardado.value = ''
  erroresCampos.value = {}
  conflictosGuardado.value = []

  if (cargandoFechas.value || cargandoCupos.value) {
    errorGuardado.value =
      'Esperá a que terminen de cargarse las fechas y los cupos.'
    return
  }

  if (rangoInvalido.value) {
    errorGuardado.value =
      'La fecha final no puede ser anterior a la inicial.'
    return
  }

  if (detalle.value.length === 0) {
    errorGuardado.value =
      'Agregá al menos una persona a una comida.'
    return
  }

  if (!editando.value && !formulario.desde) {
    errorGuardado.value =
      'Seleccioná la fecha inicial.'
    return
  }

  if (!editando.value && fechasSeleccionadas.value.length === 0) {
    errorGuardado.value =
      'Debe quedar al menos una fecha incluida en el pedido.'
    return
  }

  if (!editando.value && hayFechasOcupadas.value) {
    errorGuardado.value =
      'El período incluye fechas que ya tienen un pedido.'
    return
  }

  if (corteEdicionVencido.value) {
    errorGuardado.value =
      'El horario de corte de este pedido ya venció.'
    return
  }

  guardando.value = true

  try {
    if (editando.value) {
      await requestStore.updateRequest(props.requestId, {
        detalle: detalle.value
      })
    } else {
      await requestStore.createRequest({
        periodicidad: formulario.periodicidad,
        desde: formulario.desde,
        hasta: formulario.hasta || null,
        excluir_fechas: [...formulario.excluir_fechas],
        detalle: detalle.value
      })
    }

    await router.push({ name: 'requests' })
  } catch (error) {
    errorGuardado.value =
      error.response?.data?.error ||
      'No se pudo guardar el pedido.'
    erroresCampos.value = error.response?.data?.campos || {}

    if (error.response?.status === 409) {
      conflictosGuardado.value =
        error.response?.data?.detalle?.fechas || []

      const conflictosConPedido = conflictosGuardado.value.filter(
        conflicto => conflicto?.fecha && conflicto?.request_id
      )

      if (conflictosConPedido.length > 0) {
        fechasOcupadas.value = conflictosConPedido
      }
    }
  } finally {
    guardando.value = false
  }
}

async function cargarPersonasDisponibles() {
  cargandoPersonas.value = true
  errorPersonas.value = ''

  try {
    const metadata = await personnelService.getMetadata()

    const tipoResidente =
      (metadata.tipos_personal || []).find(tipo =>
        tipo.nombre
          ?.toLowerCase()
          .includes('residente')
      )

    const consultas = [
      personnelService.getAllPersonnel({
        sector_id: authStore.userSectorId
      })
    ]

    if (tipoResidente) {
      consultas.push(
        personnelService.getAllPersonnel({
          tipo_id: tipoResidente.id
        })
      )
    } else {
      consultas.push(Promise.resolve([]))
    }

    const [personal, personasResidentes] =
      await Promise.all(consultas)

    personalSector.value = personal
    residentes.value = personasResidentes
  } catch (error) {
    errorPersonas.value =
      error.response?.data?.error ||
      'No se pudieron cargar las personas disponibles.'
  } finally {
    cargandoPersonas.value = false
  }
}

async function cargarCupos() {
  cargandoCupos.value = true
  errorCupos.value = ''

  try {
    const data = await quotaService.getQuotas({
      page: 1,
      per_page: 25
    })

    for (const comida of comidas) {
      cuposPorComida[comida] = 0
    }

    for (const cupo of data.items || []) {
      cuposPorComida[cupo.tipoComida] =
        cupo.cupo_maximo
    }
  } catch (error) {
    errorCupos.value =
      error.response?.data?.error ||
      'No se pudieron cargar los cupos.'
  } finally {
    cargandoCupos.value = false
  }
}

async function cargarFechasOcupadas() {
  const version = ++consultaFechasVersion
  errorFechas.value = ''

  if (editando.value || !formulario.desde) {
    fechasOcupadas.value = []
    cargandoFechas.value = false
    return
  }

  const hasta = formulario.hasta || formulario.desde

  if (hasta < formulario.desde) {
    fechasOcupadas.value = []
    cargandoFechas.value = false
    return
  }

  formulario.excluir_fechas =
    formulario.excluir_fechas.filter(
      fecha =>
        fecha >= formulario.desde &&
        fecha <= hasta
    )

  cargandoFechas.value = true

  try {
    const pedidos =
      await requestService.getRequestsInRange(
        formulario.desde,
        hasta
      )

    if (version !== consultaFechasVersion) return

    fechasOcupadas.value = pedidos.map(item => ({
      fecha: item.pedido.fecha,
      request_id: item.pedido.pedido_id
    }))
  } catch (error) {
    if (version !== consultaFechasVersion) return

    fechasOcupadas.value = []
    errorFechas.value =
      error.response?.data?.error ||
      'No se pudieron consultar las fechas ocupadas.'
  } finally {
    if (version === consultaFechasVersion) {
      cargandoFechas.value = false
    }
  }
}

function moverPersona({ comida, indice, direccion }) {
  const lista = personasPorComida[comida]
  const destino = indice + direccion

  if (destino < 0 || destino >= lista.length) return

  ;[lista[indice], lista[destino]] =
    [lista[destino], lista[indice]]
}

function agregarPersonas({
  dnis,
  comidas: comidasElegidas
}) {
  for (const comida of comidasElegidas) {
    const lista = personasPorComida[comida]

    for (const dni of dnis) {
      if (lista.includes(dni)) continue

      const ordenOriginal = ordenOriginalPorComida[comida]
      const posicionOriginal = ordenOriginal.indexOf(dni)

      if (!editando.value || posicionOriginal === -1) {
        lista.push(dni)
        continue
      }

      const posicionInsercion = lista.findIndex(dniActual => {
        const posicionActual = ordenOriginal.indexOf(dniActual)
        return posicionActual === -1 || posicionActual > posicionOriginal
      })

      if (posicionInsercion === -1) {
        lista.push(dni)
      } else {
        lista.splice(posicionInsercion, 0, dni)
      }
    }
  }
}

function quitarPersona({ comida, indice }) {
  personasPorComida[comida].splice(indice, 1)
}

watch(
  [
    () => formulario.desde,
    () => formulario.hasta
  ],
  cargarFechasOcupadas
)

watch(
  () => formulario.periodicidad,
  () => {
    if (editando.value) return

    selectorPeriodo.value = ''
    formulario.desde = ''
    formulario.hasta = ''
    formulario.excluir_fechas = []
  },
  { flush: 'sync' }
)

watch(
  [
    () => formulario.periodicidad,
    () => formulario.desde,
    () => formulario.hasta,
    () => JSON.stringify(formulario.excluir_fechas),
    () => JSON.stringify(detalle.value)
  ],
  cargarPrevisualizacion
)

onMounted(() => {
  cargarConfiguracion()
  cargarPedidoParaEditar()
  cargarCupos()
  cargarPersonasDisponibles()

  reloj = window.setInterval(() => {
    ahora.value = new Date()
  }, 60000)
})

onBeforeUnmount(() => {
  if (reloj !== null) window.clearInterval(reloj)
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

.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: opacity 0.25s ease, transform 0.25s ease;
}
.fade-slide-enter-from,
.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}

@keyframes floatSlow {
  0%, 100% { transform: translate(0, 0) scale(1); }
  50% { transform: translate(40px, -30px) scale(1.1); }
}
@keyframes floatReverse {
  0%, 100% { transform: translate(0, 0) scale(1); }
  50% { transform: translate(-45px, 35px) scale(1.06); }
}
.animate-float-slow { animation: floatSlow 10s ease-in-out infinite; }
.animate-float-reverse { animation: floatReverse 12s ease-in-out infinite; }

@media (prefers-reduced-motion: reduce) {
  .anim-rise, .animate-float-slow, .animate-float-reverse { animation: none !important; }
  .btn-fx, .fade-slide-enter-active, .fade-slide-leave-active { transition: none; }
  .btn-fx:hover:not(:disabled) { transform: none; }
  .btn-shine::before { display: none; }
}
</style>

<template>
  <div class="space-y-6 p-4 text-hospital-text md:p-6">
    <div>
      <h1 class="text-xl font-bold text-hospital-strong">
        {{ editando ? `Editar pedido #${requestId}` : 'Crear pedido' }}
      </h1>

      <p class="mt-1 text-sm text-hospital-muted">
        {{
          editando
            ? 'Podés agregar o quitar personas del pedido.'
            : 'Seleccioná las fechas y las personas del pedido.'
        }}
      </p>
    </div>

    <!-- Acá construiremos el formulario. -->
  <p v-if="cargandoFormulario">
    Cargando pedido…
    </p>

    <p
    v-else-if="errorFormulario"
    role="alert"
    class="text-red-500"
    >
    {{ errorFormulario }}
    </p>

    <section
    v-else
    class="rounded-2xl border border-hospital-border
            bg-hospital-secondary p-5"
    >
    <template v-if="!editando">
        <h2 class="mb-4 font-bold text-hospital-strong">
        Fechas
        </h2>

        <div class="grid gap-4 sm:grid-cols-3">
        <div>
            <label for="request-periodicity" class="mb-2 block text-sm">
            Periodicidad
            </label>

            <select
            id="request-periodicity"
            v-model="formulario.periodicidad"
            class="w-full rounded-xl border border-hospital-border
                    bg-hospital-primary px-3 py-2"
            >
            <option value="Diario">Diario</option>
            <option value="Semanal">Semanal</option>
            <option value="Mensual">Mensual</option>
            </select>
        </div>
        <div>
            <label for="request-from" class="mb-2 block text-sm">
            Desde
            </label>

            <input
            id="request-from"
            v-model="formulario.desde"
            type="date"
            :min="fechaMinimaPermitida"
            :disabled="cargandoConfiguracion || !horarioCorte"
            class="w-full rounded-xl border border-hospital-border
                    bg-hospital-primary px-3 py-2"
            >
        </div>

        <div>
            <label for="request-to" class="mb-2 block text-sm">
            Hasta
            </label>

            <input
            id="request-to"
            v-model="formulario.hasta"
            type="date"
            :min="formulario.desde || fechaMinimaPermitida"
            :disabled="cargandoConfiguracion || !horarioCorte"
            class="w-full rounded-xl border border-hospital-border
                    bg-hospital-primary px-3 py-2"
            >
        </div>
        </div>

        <p
          v-if="rangoInvalido"
          role="alert"
          class="mt-3 text-sm text-red-500"
        >
          La fecha final no puede ser anterior a la inicial.
        </p>
    </template>

    <template v-else>
        <h2 class="font-bold text-hospital-strong">
        Fecha del pedido
        </h2>

        <p class="mt-2">
        {{ formulario.desde }}
        </p>

        <p class="mt-1 text-sm text-hospital-muted">
        La fecha no puede modificarse.
        </p>
    </template>
    </section>

    <div
      v-if="cargandoConfiguracion"
      class="rounded-xl border border-hospital-border p-4 text-sm
             text-hospital-muted"
    >
      Consultando el horario de corte…
    </div>

    <div
      v-else-if="errorConfiguracion"
      role="alert"
      class="rounded-xl border border-red-600/60 p-4 text-sm text-red-500"
    >
      {{ errorConfiguracion }}
    </div>

    <div
      v-else
      class="rounded-xl border border-hospital-border bg-hospital-soft p-4
             text-sm text-hospital-muted"
    >
      Los pedidos cierran el día anterior a las
      <strong class="text-hospital-strong">{{ horarioCorte }}</strong>.

      <span v-if="!editando">
        La primera fecha disponible es {{ fechaMinimaPermitida }}.
      </span>

      <span v-else-if="corteEdicionVencido" class="block text-red-500">
        El horario de corte de este pedido ya venció y no puede modificarse.
      </span>
    </div>
    <RequestCalendar
      v-if="
        !editando &&
        !cargandoFormulario &&
        !errorFormulario
      "
      :from="formulario.desde"
      :to="formulario.hasta"
      :periodicity="formulario.periodicidad"
      v-model:excluded="formulario.excluir_fechas"
      :occupied="fechasOcupadas"
    />

    <p
      v-if="cargandoFechas"
      role="status"
      class="text-sm text-hospital-muted"
    >
      Consultando fechas ocupadas…
    </p>

    <div
      v-else-if="errorFechas"
      role="alert"
      class="flex flex-wrap items-center gap-3 text-sm text-red-500"
    >
      <span>{{ errorFechas }}</span>

      <button
        type="button"
        class="font-semibold underline"
        @click="cargarFechasOcupadas"
      >
        Reintentar
      </button>
    </div>

    <div
      v-if="hayFechasOcupadas"
      role="alert"
      class="rounded-xl border border-red-600/60 bg-red-950/20 p-4 text-sm text-red-500"
    >
      <p class="font-semibold">
        El período incluye fechas que ya tienen un pedido.
      </p>

      <p class="mt-1">
        Para conservar la carga completa, elegí otro período o editá los pedidos existentes.
      </p>

      <ul class="mt-3 flex flex-wrap gap-2">
        <li
          v-for="pedido in fechasOcupadas"
          :key="pedido.request_id"
        >
          <RouterLink
            :to="{
              name: 'request-edit',
              params: { id: pedido.request_id }
            }"
            class="font-semibold underline"
          >
            {{ pedido.fecha }} · editar pedido #{{ pedido.request_id }}
          </RouterLink>
        </li>
      </ul>
    </div>

    <p
      v-if="cargandoCupos"
      role="status"
      class="text-sm text-hospital-muted"
    >
      Cargando cupos…
    </p>

    <div
      v-else-if="errorCupos"
      role="alert"
      class="flex flex-wrap items-center gap-3 text-sm text-red-500"
    >
      <span>{{ errorCupos }}</span>

      <button
        type="button"
        class="font-semibold underline"
        @click="cargarCupos"
      >
        Reintentar
      </button>
    </div>

    <RequestPeopleSelector
      v-if="
        !cargandoFormulario &&
        !errorFormulario &&
        !cargandoCupos
      "
      :meals="comidas"
      :sector-people="personalSector"
      :residents="residentes"
      :loading="cargandoPersonas"
      :load-error="errorPersonas"
      @add-people="agregarPersonas"
    />

    <RequestSummary
      v-if="!cargandoFormulario && !errorFormulario"
      :dates="fechasSeleccionadas"
      :meals="comidas"
      :people-by-meal="personasPorComida"
      :quotas="cuposPorComida"
      :people="personasDisponibles"
      :can-reorder="!editando"
      @remove="quitarPersona"
      @move="moverPersona"
    />

    <section
        v-if="!cargandoFormulario && !errorFormulario"
        class="rounded-2xl border border-hospital-border
                bg-hospital-secondary p-5"
        >
        <h2 class="font-bold text-hospital-strong">
            Confirmar pedido
        </h2>

        <p
            v-if="errorGuardado"
            role="alert"
            class="mt-3 text-red-500"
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
                {{ conflicto.fecha }} ya tiene un pedido.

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
            || rangoInvalido || totalPersonas === 0
            || fechasSeleccionadas.length === 0
            || hayFechasOcupadas || cargandoConfiguracion
            || !horarioCorte || corteEdicionVencido"
            class="mt-5 w-full rounded-xl bg-hospital-accent
                px-4 py-3 font-semibold text-hospital-on-accent
                disabled:opacity-50"
            @click="guardarPedido"
        >
            {{
            guardando
                ? 'Guardando…'
                : editando
                ? 'Guardar cambios'
                : 'Crear pedido'
            }}
        </button>
        </section>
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
  primeraFechaPedidoPermitida,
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

const cargandoFormulario = ref(false)
const errorFormulario = ref('')

const guardando = ref(false)
const errorGuardado = ref('')
const conflictosGuardado = ref([])

const fechasOcupadas = ref ([])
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

const hayFechasOcupadas = computed(() =>
  fechasOcupadas.value.length > 0
)

const fechaMinimaPermitida = computed(() =>
  horarioCorte.value
    ? primeraFechaPedidoPermitida(horarioCorte.value, ahora.value)
    : ''
)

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

async function cargarPedidoParaEditar() {
  if (!editando.value) return

  cargandoFormulario.value = true
  errorFormulario.value = ''

  try {
    const pedidoDetalle = await requestStore.fetchRequest(
      props.requestId
    )

    formulario.desde = pedidoDetalle.pedido.fecha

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
    // Al cambiar la frecuencia, descarta exclusiones del patrón anterior.
    formulario.excluir_fechas = []
    cargarFechasOcupadas()
  }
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

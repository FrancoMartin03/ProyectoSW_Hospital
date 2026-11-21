<!-- src/modules/requests/RequestView.vue -->
<template>
  <div class="p-4 md:p-6 space-y-6 text-hospital-text">
    <header
      class="flex flex-col gap-4 rounded-2xl border border-hospital-border
             bg-hospital-secondary/90 p-5 shadow-xl backdrop-blur-md
             sm:flex-row sm:items-center sm:justify-between"
    >
      <div>
        <div class="flex items-center gap-3">
          <span
            class="flex size-10 items-center justify-center rounded-xl
                   bg-hospital-soft text-xl text-hospital-accent"
          >
            <i class="bi bi-clipboard2-check" aria-hidden="true"></i>
          </span>

          <div>
            <h1 class="text-xl font-bold text-hospital-strong">
              Pedidos del sector
            </h1>
            <p class="text-sm text-hospital-muted">
              Consultá, filtrá y administrá los pedidos de comida.
            </p>
          </div>
        </div>
      </div>

      <div class="flex flex-wrap gap-2">
        <button
          type="button"
          :disabled="requestStore.loading"
          class="btn-shine group inline-flex items-center gap-1.5 rounded-xl border border-hospital-border
                 bg-hospital-primary px-4 py-2 text-sm font-semibold text-hospital-accent
                 transition-all duration-200 hover:-translate-y-0.5 hover:border-hospital-accent/60
                 hover:bg-hospital-soft hover:shadow-md active:scale-[0.98] disabled:opacity-50"
          @click="cargarPedidos"
        >
          <i
            class="bi bi-arrow-clockwise transition-transform duration-300 group-hover:rotate-90"
            :class="{ 'animate-spin': requestStore.loading }"
            aria-hidden="true"
          ></i>
          Actualizar
        </button>

        <RouterLink
          v-if="puedeCrear"
          :to="{ name: 'request-new' }"
          class="btn-shine group inline-flex items-center gap-1.5 rounded-xl bg-hospital-accent
                 px-4 py-2 text-sm font-semibold text-hospital-on-accent transition-all duration-200
                 hover:-translate-y-0.5 hover:shadow-lg active:scale-[0.98]"
        >
          <i
            class="bi bi-plus-lg transition-transform duration-200 group-hover:rotate-90"
            aria-hidden="true"
          ></i>
          Nuevo pedido
        </RouterLink>
      </div>
    </header>

    <div
      v-if="horarioCorte"
      class="flex items-start gap-3 rounded-xl border border-hospital-border
             bg-hospital-soft p-4 text-sm text-hospital-muted"
    >
      <i class="bi bi-clock-history mt-0.5 text-hospital-accent"></i>
      <span>
        Podés modificar o eliminar un pedido hasta las
        <strong class="text-hospital-strong">{{ horarioCorte }}</strong>
        del día anterior.
      </span>
    </div>

    <p v-else-if="errorConfiguracion" role="alert" class="text-sm text-red-500">
      {{ errorConfiguracion }}
    </p>

    <RequestFilters
      v-model:filters="filtros"
      :loading="requestStore.loading"
      @filter="aplicarFiltros"
      @reset="limpiarFiltros"
    />

    <div
      v-if="requestStore.loading"
      role="status"
      class="rounded-2xl border border-hospital-border
             bg-hospital-secondary p-12 text-center text-hospital-muted"
    >
      <i class="bi bi-arrow-repeat mr-2 animate-spin text-hospital-accent"></i>
      Cargando pedidos…
    </div>

    <div
      v-else-if="requestStore.error"
      role="alert"
      class="rounded-2xl border border-red-600/50 bg-red-950/20
             p-6 text-center"
    >
      <p class="text-red-500">{{ requestStore.error }}</p>
      <button
        type="button"
        class="btn-shine mt-3 inline-flex items-center gap-1 rounded-xl px-3 py-1.5
               font-semibold text-hospital-accent underline transition-all duration-200 hover:-translate-y-0.5"
        @click="cargarPedidos"
      >
        Reintentar
      </button>
    </div>

    <div
      v-else-if="requestStore.requestList.length === 0"
      class="rounded-2xl border border-dashed border-hospital-border
             bg-hospital-secondary p-12 text-center"
    >
      <i class="bi bi-inbox text-3xl text-hospital-muted"></i>
      <p class="mt-3 font-semibold text-hospital-strong">
        No hay pedidos para mostrar
      </p>
      <p class="mt-1 text-sm text-hospital-muted">
        Probá cambiando los filtros o creá un pedido nuevo.
      </p>
    </div>

    <div
      v-else
      class="overflow-hidden rounded-2xl border border-hospital-border
             bg-hospital-secondary shadow-xl"
    >
      <RequestTable
        :items="requestStore.requestList"
        :loading="requestStore.loading"
        :deleting="eliminando"
        :puede-editar="puedeEditar"
        :puede-eliminar="puedeEliminar"
        :horario-corte="horarioCorte"
        :ahora="ahora"
        @view="abrirDetalle"
        @delete="abrirConfirmacion"
      />

      <PaginationComponent
        :current-page="requestStore.currentPage"
        :total-pages="requestStore.totalPages"
        :per-page="requestStore.perPage"
        :disabled="requestStore.loading"
        aria-label="Paginación de pedidos"
        @page-change="cambiarPagina"
        @per-page-change="cambiarTamanoPagina"
      />
    </div>

    <RequestDetailModal
      :is-open="detalleAbierto"
      :detail="requestStore.selectedRequest"
      @close="detalleAbierto = false"
    />

    <RequestDeleteModal
      :is-open="confirmacionAbierta"
      :request="pedidoAEliminar"
      :deleting="eliminando"
      :error="errorEliminar"
      @close="cerrarConfirmacion"
      @confirm="eliminarPedido"
    />
  </div>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRequestStore } from '../../stores/requestStore'
import { useAuthStore } from '../../stores/authStore'
import RequestDeleteModal from './RequestDeleteModal.vue'
import RequestDetailModal from './RequestDetailModal.vue'
import RequestFilters from './RequestFilters.vue'
import RequestTable from './RequestTable.vue'
import PaginationComponent from '../../components/common/PaginationComponent.vue'
import { generalSettingsService } from '../../services/generalSettingsService'

const requestStore = useRequestStore()
const authStore = useAuthStore()

const puedeCrear = computed(() => authStore.hasPermission('request_new'))
const puedeEditar = computed(() => authStore.hasPermission('request_update'))
const puedeEliminar = computed(() => authStore.hasPermission('request_destroy'))

const confirmacionAbierta = ref(false)
const pedidoAEliminar = ref(null)
const eliminando = ref(false)
const errorEliminar = ref('')
const detalleAbierto = ref(false)
const horarioCorte = ref('')
const errorConfiguracion = ref('')
const ahora = ref(new Date())
let reloj = null

const filtros = ref({
  fechainicio: '',
  fechafin: '',
  tipo_comida: '',
  tipo_menu: '',
  estado: ''
})

async function cargarPedidos() {
  try {
    let data = await requestStore.fetchRequests(filtros.value)

    if (requestStore.currentPage > requestStore.totalPages) {
      requestStore.setPage(requestStore.totalPages)
      data = await requestStore.fetchRequests(filtros.value)
    }

    return data
  } catch {
    // El store ya guardó el mensaje en requestStore.error.
  }
}

async function cargarConfiguracion() {
  errorConfiguracion.value = ''

  try {
    const configuracion = await generalSettingsService.getConfiguration()
    horarioCorte.value = configuracion.horario_corte
  } catch (error) {
    horarioCorte.value = ''
    errorConfiguracion.value =
      error.response?.data?.error ||
      'No se pudo consultar el horario de corte.'
  }
}

async function abrirDetalle(id) {
  try {
    await requestStore.fetchRequest(id)
    detalleAbierto.value = true
  } catch {
    // El store ya guardó el error.
  }
}

async function cambiarPagina(pagina) {
  requestStore.setPage(pagina)
  await cargarPedidos()
}

async function cambiarTamanoPagina(nuevoPerPage) {
  if (typeof requestStore.setPerPage === 'function') {
    requestStore.setPerPage(nuevoPerPage)
  } else {
    requestStore.perPage = nuevoPerPage
  }
  requestStore.setPage(1)
  await cargarPedidos()
}

async function aplicarFiltros() {
  requestStore.setPage(1)
  await cargarPedidos()
}

async function limpiarFiltros() {
  filtros.value = {
    fechainicio: '',
    fechafin: '',
    tipo_comida: '',
    tipo_menu: '',
    estado: ''
  }

  requestStore.setPage(1)
  await cargarPedidos()
}

function abrirConfirmacion(pedido) {
  if (!puedeEliminar.value || eliminando.value) return

  pedidoAEliminar.value = pedido
  errorEliminar.value = ''
  confirmacionAbierta.value = true
}

function cerrarConfirmacion() {
  if (eliminando.value) return

  confirmacionAbierta.value = false
  pedidoAEliminar.value = null
  errorEliminar.value = ''
}

async function eliminarPedido() {
  if (
    !puedeEliminar.value ||
    !pedidoAEliminar.value ||
    eliminando.value
  ) return

  eliminando.value = true
  errorEliminar.value = ''

  try {
    await requestStore.deleteRequest(
      pedidoAEliminar.value.pedido_id
    )
  } catch (error) {
    errorEliminar.value =
      error.response?.data?.error ||
      'No pudimos eliminar el pedido.'
    return
  } finally {
    eliminando.value = false
  }

  cerrarConfirmacion()
  await cargarPedidos()
}

onMounted(() => {
  cargarConfiguracion()
  cargarPedidos()

  reloj = window.setInterval(() => {
    ahora.value = new Date()
  }, 60000)
})

onBeforeUnmount(() => {
  if (reloj !== null) window.clearInterval(reloj)
})
</script>

<style scoped>
.btn-shine {
  position: relative;
  overflow: hidden;
}

.btn-shine::after {
  content: '';
  position: absolute;
  top: 0;
  left: -120%;
  width: 65%;
  height: 100%;
  background: linear-gradient(
    90deg,
    transparent,
    rgba(255, 255, 255, 0.28),
    transparent
  );
  transform: skewX(-20deg);
  transition: left 0.55s ease;
  pointer-events: none;
}

.btn-shine:hover::after {
  left: 140%;
}
</style>
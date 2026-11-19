<template>
  <div class="p-4 md:p-6 space-y-6 text-hospital-text">
    <h1 class="text-xl font-bold text-hospital-strong">
      Pedidos del sector
    </h1>

    <div
      v-if="horarioCorte"
      class="rounded-xl border border-hospital-border bg-hospital-soft p-4
             text-sm text-hospital-muted"
    >
      Los pedidos pueden editarse o eliminarse hasta el día anterior a las
      <strong class="text-hospital-strong">{{ horarioCorte }}</strong>.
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
    <p v-if="requestStore.loading">
      Cargando pedidos…
    </p>

    <p v-else-if="requestStore.error">
      {{ requestStore.error }}
    </p>

    <p v-else-if="requestStore.requestList.length === 0">
      No hay pedidos para mostrar.
    </p>

    <div
      v-else
      class="overflow-x-auto rounded-2xl border border-hospital-border bg-hospital-secondary"
    >
      <table class="w-full text-left border-collapse">
        <caption class="sr-only">
          Pedidos correspondientes al sector
        </caption>

        <thead>
          <tr
            class="bg-hospital-primary text-xs uppercase
                  tracking-wider text-hospital-accent
                  border-b border-hospital-border"
          >
            <th scope="col" class="py-4 px-5">ID</th>
            <th scope="col" class="py-4 px-5">Fecha</th>
            <th scope="col" class="py-4 px-5">Estado</th>
            <th scope="col" class="py-4 px-5">Totales por comida</th>
            <th scope="col" class="py-4 px-5 text-right">Acciones</th>
          </tr>
        </thead>

        <tbody class="divide-y divide-hospital-border text-sm">
          <tr
            v-for="item in requestStore.requestList"
            :key="item.pedido.pedido_id"
            class="hover:bg-hospital-soft"
          >
            <td class="py-4 px-5 font-mono text-hospital-muted">
              #{{ item.pedido.pedido_id }}
            </td>

            <td class="py-4 px-5 text-hospital-strong">
              {{ item.pedido.fecha }}
            </td>

            <td class="py-4 px-5">
              <span
                class="inline-block rounded-full border
                      border-hospital-border bg-hospital-soft
                      px-3 py-1 text-hospital-accent"
              >
                {{ item.pedido.estado }}
              </span>
            </td>
            <td class="py-4 px-5">
              <div
                v-for="(menus, comida) in item.totales"
                :key="comida"
                class="mb-1"
              >
                <strong>{{ comida }}:</strong>

                <span
                  v-for="(cantidad, menu) in menus"
                  :key="menu"
                  class="ml-2"
                >
                  {{ menu }}: {{ cantidad }}
                </span>
              </div>
            </td>
            <td class="py-4 px-5 text-right">
              <button
                type="button"
                :aria-label="`Ver detalle del pedido ${item.pedido.pedido_id}`"
                class="rounded-xl border border-hospital-border px-3 py-2
                      text-hospital-accent disabled:opacity-50"
                :disabled="requestStore.loading"
                @click="abrirDetalle(item.pedido.pedido_id)"
              >
                Ver detalle
              </button>
              <button
                v-if="
                  puedeEliminar &&
                  puedeModificarPedido(item.pedido)
                "
                type="button"
                :disabled="eliminando"
                class="ml-2 rounded-xl border border-red-600
                      px-3 py-2 text-red-500 disabled:opacity-50"
                @click="abrirConfirmacion(item.pedido)"
              >
                Eliminar
              </button>
              <RouterLink
                v-if="
                  puedeEditar &&
                  puedeModificarPedido(item.pedido)
                "
                :to="{
                  name: 'request-edit',
                  params: { id: item.pedido.pedido_id }
                }"
                class="ml-2 rounded-xl border border-hospital-border
                      px-3 py-2 text-hospital-accent"
              >
                Editar
              </RouterLink>

              <span
                v-if="
                  item.pedido.estado === 'Confirmado' &&
                  corteVencido(item.pedido.fecha)
                "
                class="ml-2 text-xs text-hospital-muted"
              >
                Corte vencido
              </span>
            </td>
          </tr>
        </tbody>
      </table>
      <footer
        class="flex items-center justify-between gap-4
              border-t border-hospital-border
              bg-hospital-primary px-5 py-4"
      >
        <button
          type="button"
          :disabled="requestStore.loading || requestStore.currentPage <= 1"
          class="rounded-xl border border-hospital-border px-3 py-2
                text-hospital-accent disabled:cursor-not-allowed
                disabled:opacity-40"
          @click="cambiarPagina(requestStore.currentPage - 1)"
        >
          Anterior
        </button>

        <span class="text-sm text-hospital-subtle">
          Página {{ requestStore.currentPage }}
          de {{ requestStore.totalPages }}
        </span>

        <button
          type="button"
          :disabled="
            requestStore.loading ||
            requestStore.currentPage >= requestStore.totalPages
          "
          class="rounded-xl border border-hospital-border px-3 py-2
                text-hospital-accent disabled:cursor-not-allowed
                disabled:opacity-40"
          @click="cambiarPagina(requestStore.currentPage + 1)"
        >
          Siguiente
        </button>
      </footer>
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
import { generalSettingsService } from '../../services/generalSettingsService'
import { vencioCortePedido } from '../../utils/fechas'

const requestStore = useRequestStore()
const authStore = useAuthStore()
const puedeEliminar = computed(() => authStore.hasPermission('request_destroy'))
const confirmacionAbierta = ref(false)
const pedidoAEliminar = ref(null)
const puedeEditar = computed(() => authStore.hasPermission('request_update'))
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

function corteVencido(fecha) {
  return horarioCorte.value
    ? vencioCortePedido(fecha, horarioCorte.value, ahora.value)
    : false
}

function puedeModificarPedido(pedido) {
  return pedido.estado === 'Confirmado' &&
    horarioCorte.value &&
    !corteVencido(pedido.fecha)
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
  if (
    !puedeEliminar.value ||
    !puedeModificarPedido(pedido) ||
    eliminando.value
  ) return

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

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
          class="rounded-xl border border-hospital-border px-4 py-2
                 text-sm font-semibold text-hospital-accent
                 disabled:opacity-50"
          @click="cargarPedidos"
        >
          <i class="bi bi-arrow-clockwise mr-1" aria-hidden="true"></i>
          Actualizar
        </button>

        <RouterLink
          v-if="puedeCrear"
          :to="{ name: 'request-new' }"
          class="rounded-xl bg-hospital-accent px-4 py-2 text-sm
                 font-semibold text-hospital-on-accent"
        >
          <i class="bi bi-plus-lg mr-1" aria-hidden="true"></i>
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
        class="mt-3 font-semibold text-hospital-accent underline"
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
      <div class="divide-y divide-hospital-border md:hidden">
        <article
          v-for="item in requestStore.requestList"
          :key="`mobile-${item.pedido.pedido_id}`"
          class="space-y-4 p-4"
        >
          <div class="flex items-start justify-between gap-3">
            <div>
              <span class="text-xs text-hospital-muted">
                Pedido n.º {{ item.pedido.pedido_id }}
              </span>
              <h2 class="font-semibold text-hospital-strong">
                {{ formatoCorto(item.pedido.fecha) }}
              </h2>
            </div>

            <span
              class="rounded-full border px-3 py-1 text-xs font-semibold"
              :class="clasesEstado(item.pedido.estado)"
            >
              {{ item.pedido.estado }}
            </span>
          </div>

          <div class="flex flex-wrap gap-2">
            <span
              v-for="(menus, comida) in item.totales"
              :key="comida"
              class="rounded-lg border border-hospital-border
                     bg-hospital-primary px-2 py-1 text-xs"
            >
              <strong>{{ comida }}</strong>: {{ sumarMenus(menus) }}
            </span>
          </div>

          <div class="flex flex-wrap gap-2">
            <button
              type="button"
              class="rounded-xl border border-hospital-border px-3 py-2
                     text-sm text-hospital-accent"
              @click="abrirDetalle(item.pedido.pedido_id)"
            >
              Ver detalle
            </button>

            <RouterLink
              v-if="puedeEditar && puedeModificarPedido(item.pedido)"
              :to="{
                name: 'request-edit',
                params: { id: item.pedido.pedido_id }
              }"
              class="rounded-xl border border-hospital-border px-3 py-2
                     text-sm text-hospital-accent"
            >
              Modificar
            </RouterLink>

            <button
              v-if="puedeEliminar && puedeModificarPedido(item.pedido)"
              type="button"
              :disabled="eliminando"
              class="rounded-xl border border-red-600 px-3 py-2
                     text-sm text-red-500 disabled:opacity-50"
              @click="abrirConfirmacion(item.pedido)"
            >
              Eliminar
            </button>

            <span
              v-if="item.pedido.estado === 'Confirmado' && corteVencido(item.pedido.fecha)"
              class="self-center rounded-lg bg-hospital-soft px-2 py-1
                     text-xs text-hospital-muted"
            >
              Edición cerrada
            </span>
          </div>
        </article>
      </div>

      <div class="hidden overflow-x-auto md:block">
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
            <th scope="col" class="py-4 px-5">N.º</th>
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
              {{ formatoCorto(item.pedido.fecha) }}
            </td>

            <td class="py-4 px-5">
              <span
                class="inline-block rounded-full border
                      px-3 py-1 text-xs font-semibold"
                :class="clasesEstado(item.pedido.estado)"
              >
                {{ item.pedido.estado }}
              </span>
            </td>
            <td class="py-4 px-5">
              <div class="flex min-w-52 flex-wrap gap-2">
                <span
                v-for="(menus, comida) in item.totales"
                :key="comida"
                class="rounded-lg border border-hospital-border
                       bg-hospital-primary px-2 py-1 text-xs"
              >
                <strong>{{ comida }}</strong>: {{ sumarMenus(menus) }}
              </span>
              </div>
            </td>
            <td class="py-4 px-5 text-right">
              <div class="flex min-w-max justify-end gap-2">
              <button
                type="button"
                :aria-label="`Ver detalle del pedido ${item.pedido.pedido_id}`"
                class="rounded-xl border border-hospital-border px-3 py-2
                      text-hospital-accent disabled:opacity-50"
                :disabled="requestStore.loading"
                @click="abrirDetalle(item.pedido.pedido_id)"
              >
                Ver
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
                class="rounded-xl border border-hospital-border
                       px-3 py-2 text-hospital-accent"
              >
                Modificar
              </RouterLink>

              <button
                v-if="puedeEliminar && puedeModificarPedido(item.pedido)"
                type="button"
                :disabled="eliminando"
                class="rounded-xl border border-red-600 px-3 py-2
                       text-red-500 disabled:opacity-50"
                @click="abrirConfirmacion(item.pedido)"
              >
                Eliminar
              </button>

              <span
                v-if="
                  item.pedido.estado === 'Confirmado' &&
                  corteVencido(item.pedido.fecha)
                "
                class="self-center rounded-lg bg-hospital-soft px-2 py-1
                       text-xs text-hospital-muted"
              >
                Edición cerrada
              </span>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
      </div>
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
import { formatoCorto, vencioCortePedido } from '../../utils/fechas'

const requestStore = useRequestStore()
const authStore = useAuthStore()
const puedeCrear = computed(() => authStore.hasPermission('request_new'))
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

function sumarMenus(menus) {
  return Object.values(menus || {}).reduce(
    (total, cantidad) => total + Number(cantidad || 0),
    0
  )
}

function clasesEstado(estado) {
  return {
    Confirmado: 'border-sky-700/50 bg-sky-950/20 text-sky-400',
    Autorizado: 'border-emerald-700/50 bg-emerald-950/20 text-emerald-400',
    Rechazado: 'border-red-700/50 bg-red-950/20 text-red-400'
  }[estado] || 'border-hospital-border bg-hospital-soft text-hospital-muted'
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

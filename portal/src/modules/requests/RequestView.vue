<template>
  <div class="p-4 md:p-6 space-y-6 text-hospital-text relative min-h-full">
    <div class="relative z-10 space-y-6">
      <header
        class="anim-rise rounded-2xl border border-hospital-border bg-hospital-secondary p-5 shadow-xl
               flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 transition-all duration-300 hover:border-hospital-accent/30"
        style="--d: 0ms"
      >
        <div>
          <h1 class="text-xl font-bold text-hospital-strong m-0 tracking-tight">
            Pedidos del sector
          </h1>
          <p
            v-if="horarioCorte"
            class="mt-1 text-xs sm:text-sm text-hospital-muted m-0"
          >
            Los pedidos pueden editarse o eliminarse hasta el día anterior a las
            <strong class="text-hospital-strong">{{ horarioCorte }}</strong>.
          </p>
        </div>

        <RouterLink
          :to="{ name: 'request-new' }"
          class="btn-fx btn-shine relative overflow-hidden self-start sm:self-auto inline-flex items-center gap-2 rounded-xl bg-hospital-accent px-4 py-2.5 text-xs sm:text-sm font-semibold text-hospital-on-accent shadow-md hover:bg-hospital-accent-hover no-underline transition-all"
        >
          <i class="bi bi-plus-circle-fill"></i>
          <span>Nuevo pedido</span>
        </RouterLink>
      </header>

      <p v-if="errorConfiguracion" role="alert" class="text-sm text-red-500">
        {{ errorConfiguracion }}
      </p>

      <RequestFilters
        v-model:filters="filtros"
        :loading="requestStore.loading"
        @filter="aplicarFiltros"
        @reset="limpiarFiltros"
      />

      <p v-if="requestStore.loading" class="text-sm text-hospital-muted flex items-center gap-2">
        <i class="bi bi-arrow-repeat animate-spin text-hospital-accent"></i>
        <span>Cargando pedidos…</span>
      </p>

      <p v-else-if="requestStore.error" class="text-sm text-red-500">
        {{ requestStore.error }}
      </p>

      <div
        v-else-if="requestStore.requestList.length === 0"
        class="anim-rise rounded-2xl border border-hospital-border bg-hospital-secondary p-10 text-center text-sm text-hospital-muted italic"
        style="--d: 140ms"
      >
        No hay pedidos para mostrar.
      </div>

      <section
        v-else
        class="anim-rise overflow-hidden rounded-2xl border border-hospital-border bg-hospital-secondary shadow-xl"
        style="--d: 160ms"
      >
        <!-- TABLA ESCRITORIO -->
        <div class="hidden md:block overflow-x-auto">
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

            <TransitionGroup tag="tbody" name="row" class="divide-y divide-hospital-border/50 text-sm">
              <tr
                v-for="(item, index) in requestStore.requestList"
                :key="item.pedido.pedido_id"
                :style="{ '--i': Math.min(index, 10) }"
                class="row-fx cursor-pointer hover:bg-hospital-accent/10 transition-colors duration-150"
                @click="abrirDetalle(item.pedido.pedido_id)"
              >
                <td class="py-4 px-5 font-mono font-semibold text-hospital-muted">
                  #{{ item.pedido.pedido_id }}
                </td>

                <td class="py-4 px-5 font-medium text-hospital-strong">
                  {{ item.pedido.fecha }}
                </td>

                <td class="py-4 px-5">
                  <span
                    class="badge-fx inline-block rounded-full border
                           border-hospital-border bg-hospital-soft
                           px-3 py-1 text-xs font-semibold text-hospital-accent"
                  >
                    {{ item.pedido.estado }}
                  </span>
                </td>

                <td class="py-4 px-5">
                  <div
                    v-for="(menus, comida) in item.totales"
                    :key="comida"
                    class="mb-1 last:mb-0"
                  >
                    <strong class="text-hospital-strong">{{ comida }}:</strong>

                    <span
                      v-for="(cantidad, menu) in menus"
                      :key="menu"
                      class="ml-2 inline-block rounded-md bg-hospital-primary px-2 py-0.5 text-xs text-hospital-subtle"
                    >
                      {{ menu }}: <strong class="text-hospital-strong">{{ cantidad }}</strong>
                    </span>
                  </div>
                </td>

                <td class="py-4 px-5 text-right" @click.stop>
                  <div class="inline-flex flex-wrap items-center justify-end gap-2">
                    <button
                      type="button"
                      :aria-label="`Ver detalle del pedido ${item.pedido.pedido_id}`"
                      class="btn-fx rounded-xl border border-hospital-border bg-hospital-primary px-3 py-2
                             text-xs font-semibold text-hospital-accent hover:border-hospital-accent/50 disabled:opacity-50 cursor-pointer"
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
                      class="btn-fx rounded-xl border border-red-600/70 bg-hospital-primary
                             px-3 py-2 text-xs font-semibold text-red-500 hover:bg-red-950/30 disabled:opacity-50 cursor-pointer"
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
                      class="btn-fx rounded-xl border border-hospital-border bg-hospital-primary
                             px-3 py-2 text-xs font-semibold text-hospital-accent hover:border-hospital-accent/50 no-underline"
                    >
                      Editar
                    </RouterLink>

                    <span
                      v-if="
                        item.pedido.estado === 'Confirmado' &&
                        corteVencido(item.pedido.fecha)
                      "
                      class="text-xs text-hospital-muted italic"
                    >
                      Corte vencido
                    </span>
                  </div>
                </td>
              </tr>
            </TransitionGroup>
          </table>
        </div>

        <!-- TARJETAS MÓVIL -->
        <TransitionGroup tag="div" name="card" class="block md:hidden p-4 space-y-3">
          <article
            v-for="(item, index) in requestStore.requestList"
            :key="item.pedido.pedido_id"
            :style="{ '--i': Math.min(index, 10) }"
            class="card-fx cursor-pointer rounded-xl border border-hospital-border bg-hospital-primary p-4 shadow-md space-y-3 hover:border-hospital-accent/50 transition-all"
            @click="abrirDetalle(item.pedido.pedido_id)"
          >
            <div class="flex items-center justify-between gap-2">
              <div>
                <span class="font-mono text-xs font-bold text-hospital-accent">#{{ item.pedido.pedido_id }}</span>
                <h3 class="text-base font-bold text-hospital-strong m-0">{{ item.pedido.fecha }}</h3>
              </div>

              <span class="rounded-full border border-hospital-border bg-hospital-soft px-3 py-1 text-xs font-semibold text-hospital-accent">
                {{ item.pedido.estado }}
              </span>
            </div>

            <div class="space-y-1.5 border-t border-hospital-border/60 pt-2.5 text-xs">
              <div
                v-for="(menus, comida) in item.totales"
                :key="comida"
                class="flex flex-wrap items-center gap-1.5"
              >
                <strong class="text-hospital-strong">{{ comida }}:</strong>
                <span
                  v-for="(cantidad, menu) in menus"
                  :key="menu"
                  class="rounded bg-hospital-secondary px-2 py-0.5 text-hospital-subtle"
                >
                  {{ menu }}: {{ cantidad }}
                </span>
              </div>
            </div>

            <div class="flex flex-wrap items-center justify-end gap-2 border-t border-hospital-border/60 pt-2.5" @click.stop>
              <button
                type="button"
                :aria-label="`Ver detalle del pedido ${item.pedido.pedido_id}`"
                class="btn-fx rounded-lg border border-hospital-border px-3 py-1.5 text-xs font-semibold text-hospital-accent cursor-pointer"
                :disabled="requestStore.loading"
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
                class="btn-fx rounded-lg border border-hospital-border px-3 py-1.5 text-xs font-semibold text-hospital-accent no-underline"
              >
                Editar
              </RouterLink>

              <button
                v-if="puedeEliminar && puedeModificarPedido(item.pedido)"
                type="button"
                :disabled="eliminando"
                class="btn-fx rounded-lg border border-red-600/70 px-3 py-1.5 text-xs font-semibold text-red-500 cursor-pointer"
                @click="abrirConfirmacion(item.pedido)"
              >
                Eliminar
              </button>

              <span
                v-if="item.pedido.estado === 'Confirmado' && corteVencido(item.pedido.fecha)"
                class="text-xs text-hospital-muted italic"
              >
                Corte vencido
              </span>
            </div>
          </article>
        </TransitionGroup>

        <footer
          class="flex items-center justify-between gap-4
                 border-t border-hospital-border
                 bg-hospital-primary px-5 py-4"
        >
          <button
            type="button"
            :disabled="requestStore.loading || requestStore.currentPage <= 1"
            class="btn-fx rounded-xl border border-hospital-border bg-hospital-primary px-3.5 py-2
                   text-xs sm:text-sm font-medium text-hospital-accent hover:border-hospital-accent/50
                   disabled:cursor-not-allowed disabled:opacity-40 cursor-pointer"
            @click="cambiarPagina(requestStore.currentPage - 1)"
          >
            Anterior
          </button>

          <span class="text-xs sm:text-sm text-hospital-subtle">
            Página <strong class="text-hospital-strong">{{ requestStore.currentPage }}</strong>
            de <strong class="text-hospital-strong">{{ requestStore.totalPages }}</strong>
          </span>

          <button
            type="button"
            :disabled="
              requestStore.loading ||
              requestStore.currentPage >= requestStore.totalPages
            "
            class="btn-fx rounded-xl border border-hospital-border bg-hospital-primary px-3.5 py-2
                   text-xs sm:text-sm font-medium text-hospital-accent hover:border-hospital-accent/50
                   disabled:cursor-not-allowed disabled:opacity-40 cursor-pointer"
            @click="cambiarPagina(requestStore.currentPage + 1)"
          >
            Siguiente
          </button>
        </footer>
      </section>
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
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue'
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

function setScrollLocked(locked) {
  const overflowValue = locked ? 'hidden' : ''
  document.documentElement.style.overflow = overflowValue
  document.body.style.overflow = overflowValue
}

watch(
  [detalleAbierto, confirmacionAbierta],
  ([abiertoDetalle, abiertoConfirmacion]) => {
    setScrollLocked(abiertoDetalle || abiertoConfirmacion)
  },
  { immediate: true }
)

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
  setScrollLocked(false)
  if (reloj !== null) window.clearInterval(reloj)
})
</script>

<style scoped>
@keyframes rise {
  from { opacity: 0; transform: translateY(14px) scale(0.99); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}
.anim-rise {
  animation: rise 0.5s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  animation-delay: var(--d, 0ms);
}

.row-enter-active {
  animation: rowIn 0.35s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  animation-delay: calc(var(--i, 0) * 35ms);
}
.row-leave-active { display: none; }
@keyframes rowIn {
  from { opacity: 0; transform: translateX(-10px); }
  to   { opacity: 1; transform: translateX(0); }
}

.row-fx td:first-child { transition: box-shadow 0.2s ease; }
.row-fx:hover td:first-child { box-shadow: inset 3px 0 0 var(--accent); }

.badge-fx { transition: transform 0.22s cubic-bezier(0.34, 1.56, 0.64, 1); }
.row-fx:hover .badge-fx { transform: scale(1.05); }

.card-enter-active {
  animation: cardIn 0.4s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  animation-delay: calc(var(--i, 0) * 50ms);
}
.card-leave-active { display: none; }
@keyframes cardIn {
  from { opacity: 0; transform: translateY(12px) scale(0.98); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}

.btn-fx {
  transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s, background-color 0.2s, border-color 0.2s;
}
.btn-fx:hover:not(:disabled) { transform: translateY(-2px); }
.btn-fx:active:not(:disabled) { transform: scale(0.95); }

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

@media (prefers-reduced-motion: reduce) {
  .anim-rise, .row-enter-active, .card-enter-active { animation: none !important; }
  .btn-fx, .badge-fx { transition: none; }
  .btn-fx:hover:not(:disabled) { transform: none; }
  .btn-shine::before { display: none; }
}
</style>
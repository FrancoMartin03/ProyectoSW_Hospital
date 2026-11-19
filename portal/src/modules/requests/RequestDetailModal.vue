<template>
  <Teleport to="body">
    <dialog
      ref="dialogo"
      class="modal-dialog m-auto w-[calc(100%_-_2rem)] max-w-4xl max-h-[90dvh]
             overflow-y-auto rounded-2xl border border-hospital-border
             bg-hospital-secondary p-0 text-hospital-text shadow-2xl"
      aria-labelledby="request-detail-title"
      @cancel.prevent="cerrar"
    >
      <template v-if="detail">
        <header
          class="sticky top-0 z-10 flex items-center justify-between gap-4
                 border-b border-hospital-border bg-hospital-secondary/95 backdrop-blur-md p-5"
        >
          <div>
            <h2
              id="request-detail-title"
              class="text-lg font-bold text-hospital-strong m-0"
            >
              Pedido #{{ detail.pedido.pedido_id }}
            </h2>

            <p class="mt-0.5 text-sm text-hospital-muted m-0">
              {{ formatearFecha(detail.pedido.fecha) }} ·
              <span class="font-semibold text-hospital-accent">{{ detail.pedido.estado }}</span>
            </p>

            <p class="mt-1 text-xs text-hospital-muted m-0">
              Última modificación:
              {{ formatearFechaHora(detail.pedido.ultimaModificacion) }}
            </p>
          </div>

          <button
            type="button"
            aria-label="Cerrar detalle"
            class="close-btn rounded-xl border border-hospital-border bg-hospital-primary px-3 py-1.5 text-lg leading-none text-hospital-subtle hover:border-hospital-accent/50 hover:text-hospital-strong cursor-pointer"
            @click="cerrar"
          >
            ×
          </button>
        </header>

        <section class="space-y-6 p-5">
          <div
            v-if="detail.motivo_rechazo"
            class="rounded-xl border border-red-600/60 bg-red-950/20 p-4"
          >
            <h3 class="font-bold text-red-500 text-sm">
              Motivo de rechazo
            </h3>

            <p class="mt-1 text-sm">
              {{ detail.motivo_rechazo }}
            </p>
          </div>

          <div class="grid gap-4 md:grid-cols-2">
            <article
              v-for="bloque in bloquesTotales"
              :key="bloque.titulo"
              class="rounded-xl border border-hospital-border
                     bg-hospital-primary p-4 transition-all duration-200 hover:border-hospital-accent/40"
            >
              <div class="flex items-center justify-between gap-3 border-b border-hospital-border/60 pb-2.5">
                <h3 class="font-bold text-hospital-strong text-sm">
                  {{ bloque.titulo }}
                </h3>

                <strong class="rounded-full bg-hospital-soft px-2.5 py-0.5 text-xs text-hospital-accent">
                  {{ sumarTotales(bloque.totales) }}
                </strong>
              </div>

              <p
                v-if="Object.keys(bloque.totales).length === 0"
                class="mt-3 text-sm text-hospital-muted italic"
              >
                Sin cantidades.
              </p>

              <div v-else class="mt-3 space-y-3 text-sm">
                <div
                  v-for="(menus, comida) in bloque.totales"
                  :key="comida"
                >
                  <strong class="block text-hospital-strong text-xs uppercase tracking-wider">
                    {{ comida }}
                  </strong>

                  <ul class="mt-1.5 space-y-1 text-xs">
                    <li
                      v-for="(cantidad, menu) in menus"
                      :key="menu"
                      class="flex justify-between gap-3 rounded-md bg-hospital-secondary/70 px-2.5 py-1"
                    >
                      <span>{{ menu }}</span>
                      <strong class="text-hospital-strong">{{ cantidad }}</strong>
                    </li>
                  </ul>
                </div>
              </div>
            </article>
          </div>

          <div class="overflow-x-auto rounded-xl border border-hospital-border bg-hospital-primary">
            <div class="border-b border-hospital-border px-4 py-3">
              <h3 class="font-bold text-hospital-strong text-sm m-0">
                Personas incluidas
              </h3>
            </div>

            <table class="w-full text-left text-sm border-collapse">
              <thead>
                <tr class="border-b border-hospital-border bg-hospital-secondary/60 text-xs uppercase tracking-wider text-hospital-accent">
                  <th class="px-4 py-2.5">DNI</th>
                  <th class="px-4 py-2.5">Nombre</th>
                  <th class="px-4 py-2.5">Comida</th>
                  <th class="px-4 py-2.5">Menú</th>
                  <th class="px-4 py-2.5">Condición</th>
                </tr>
              </thead>

              <tbody class="divide-y divide-hospital-border/50">
                <tr
                  v-for="solicitud in detail.solicitudes"
                  :key="`${solicitud.dni}-${solicitud.tipoComida}`"
                  class="hover:bg-hospital-accent/5 transition-colors"
                >
                  <td class="px-4 py-2.5 font-mono text-xs text-hospital-muted">{{ solicitud.dni }}</td>
                  <td class="px-4 py-2.5 font-medium text-hospital-strong">{{ solicitud.nombre }}</td>
                  <td class="px-4 py-2.5">{{ solicitud.tipoComida }}</td>
                  <td class="px-4 py-2.5">{{ solicitud.tipoMenu }}</td>
                  <td class="px-4 py-2.5">
                    <span
                      class="font-semibold text-xs"
                      :class="
                        solicitud.condicion === 'Regular'
                          ? 'text-emerald-500'
                          : solicitud.condicion === 'Excepción'
                            ? 'text-amber-500'
                            : 'text-hospital-muted'
                      "
                    >
                      {{ solicitud.condicion || 'Sin condición' }}
                    </span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>
      </template>
    </dialog>
  </Teleport>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, ref, watch } from 'vue'

const props = defineProps({
  isOpen: Boolean,
  detail: {
    type: Object,
    default: null
  }
})

const emit = defineEmits(['close'])
const dialogo = ref(null)

const bloquesTotales = computed(() => [
  {
    titulo: 'Cantidades solicitadas',
    totales: props.detail?.totales || {}
  },
  {
    titulo: 'Cantidades autorizadas',
    totales: props.detail?.totales_autorizados || {}
  }
])

watch(
  () => props.isOpen,
  async (abierto) => {
    if (abierto) {
      await nextTick()

      if (dialogo.value && !dialogo.value.open) {
        dialogo.value.showModal()
      }
    } else {
      dialogo.value?.close()
    }
  },
  { immediate: true }
)

function cerrar() {
  emit('close')
}

function sumarTotales(totales) {
  return Object.values(totales || {}).reduce(
    (total, menus) =>
      total + Object.values(menus || {}).reduce(
        (subtotal, cantidad) => subtotal + Number(cantidad || 0),
        0
      ),
    0
  )
}

function formatearFecha(fecha) {
  if (!fecha) return '—'

  return new Intl.DateTimeFormat('es-AR', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    timeZone: 'UTC'
  }).format(new Date(`${fecha}T00:00:00Z`))
}

function formatearFechaHora(fechaHora) {
  if (!fechaHora) return '—'

  return new Intl.DateTimeFormat('es-AR', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  }).format(new Date(fechaHora))
}

onBeforeUnmount(() => {
  dialogo.value?.close()
})
</script>

<style scoped>
.modal-dialog[open] {
  animation: dialogPop 0.3s cubic-bezier(0.22, 1, 0.36, 1);
}

@keyframes dialogPop {
  from { opacity: 0; transform: translateY(16px) scale(0.96); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}

dialog::backdrop {
  background: rgb(0 0 0 / 65%);
  backdrop-filter: blur(4px);
  animation: backdropFade 0.25s ease;
}

@keyframes backdropFade {
  from { opacity: 0; }
  to   { opacity: 1; }
}

.close-btn {
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), border-color 0.2s, color 0.2s;
}
.close-btn:hover { transform: rotate(90deg) scale(1.06); }
.close-btn:active { transform: scale(0.92); }

@media (prefers-reduced-motion: reduce) {
  .modal-dialog[open], dialog::backdrop { animation: none; }
  .close-btn { transition: none; }
  .close-btn:hover { transform: none; }
}
</style>
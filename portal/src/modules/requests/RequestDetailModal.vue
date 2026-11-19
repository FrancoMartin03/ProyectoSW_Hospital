<template>
  <Teleport to="body">
    <dialog
      ref="dialogo"
      class="m-auto w-[calc(100%_-_2rem)] max-w-4xl max-h-[90dvh]
             overflow-y-auto rounded-2xl border border-hospital-border
             bg-hospital-secondary p-0 text-hospital-text shadow-2xl"
      aria-labelledby="request-detail-title"
      @cancel.prevent="cerrar"
    >
      <template v-if="detail">
        <header
          class="flex items-center justify-between gap-4
                 border-b border-hospital-border p-5"
        >
          <div>
            <h2
              id="request-detail-title"
              class="text-lg font-bold text-hospital-strong"
            >
              Pedido #{{ detail.pedido.pedido_id }}
            </h2>

            <p class="text-sm text-hospital-muted">
              {{ formatearFecha(detail.pedido.fecha) }} · {{ detail.pedido.estado }}
            </p>

            <p class="mt-1 text-xs text-hospital-muted">
              Última modificación:
              {{ formatearFechaHora(detail.pedido.ultimaModificacion) }}
            </p>
          </div>

          <button
            type="button"
            aria-label="Cerrar detalle"
            class="rounded-lg border border-hospital-border px-3 py-1"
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
            <h3 class="font-bold text-red-500">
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
                     bg-hospital-primary p-4"
            >
              <div class="flex items-center justify-between gap-3">
                <h3 class="font-bold text-hospital-strong">
                  {{ bloque.titulo }}
                </h3>

                <strong>{{ sumarTotales(bloque.totales) }}</strong>
              </div>

              <p
                v-if="Object.keys(bloque.totales).length === 0"
                class="mt-3 text-sm text-hospital-muted"
              >
                Sin cantidades.
              </p>

              <div v-else class="mt-3 space-y-3 text-sm">
                <div
                  v-for="(menus, comida) in bloque.totales"
                  :key="comida"
                >
                  <strong class="block text-hospital-strong">
                    {{ comida }}
                  </strong>

                  <ul class="mt-1 space-y-1">
                    <li
                      v-for="(cantidad, menu) in menus"
                      :key="menu"
                      class="flex justify-between gap-3"
                    >
                      <span>{{ menu }}</span>
                      <strong>{{ cantidad }}</strong>
                    </li>
                  </ul>
                </div>
              </div>
            </article>
          </div>

          <div class="overflow-x-auto">
            <h3 class="mb-2 font-bold text-hospital-strong">
              Personas incluidas
            </h3>

            <table class="w-full text-left text-sm">
              <thead>
                <tr class="border-b border-hospital-border">
                  <th class="px-3 py-2">DNI</th>
                  <th class="px-3 py-2">Nombre</th>
                  <th class="px-3 py-2">Comida</th>
                  <th class="px-3 py-2">Menú</th>
                  <th class="px-3 py-2">Condición</th>
                </tr>
              </thead>

              <tbody class="divide-y divide-hospital-border">
                <tr
                  v-for="solicitud in detail.solicitudes"
                  :key="`${solicitud.dni}-${solicitud.tipoComida}`"
                >
                  <td class="px-3 py-2">{{ solicitud.dni }}</td>
                  <td class="px-3 py-2">{{ solicitud.nombre }}</td>
                  <td class="px-3 py-2">{{ solicitud.tipoComida }}</td>
                  <td class="px-3 py-2">{{ solicitud.tipoMenu }}</td>
                  <td class="px-3 py-2">
                    <span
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
dialog::backdrop {
  background: rgb(0 0 0 / 60%);
}
</style>

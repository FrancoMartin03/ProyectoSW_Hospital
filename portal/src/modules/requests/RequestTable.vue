<!-- src/modules/requests/RequestTable.vue -->
<template>
  <div>
    <!-- Vista móvil -->
    <div class="divide-y divide-hospital-border md:hidden">
      <article
        v-for="item in items"
        :key="`mobile-${item.pedido.pedido_id}`"
        class="cursor-pointer space-y-4 p-4 transition-colors duration-200 hover:bg-hospital-soft/80"
        @click="$emit('view', item.pedido.pedido_id)"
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

        <div class="flex flex-wrap gap-2" @click.stop>
          <button
            type="button"
            class="btn-shine rounded-xl border border-hospital-border bg-hospital-primary
                   px-3 py-2 text-sm text-hospital-accent transition-all duration-200
                   hover:-translate-y-0.5 hover:border-hospital-accent/60 hover:bg-hospital-soft"
            @click="$emit('view', item.pedido.pedido_id)"
          >
            Ver detalle
          </button>

          <RouterLink
            v-if="puedeEditar && puedeModificarPedido(item.pedido)"
            :to="{
              name: 'request-edit',
              params: { id: item.pedido.pedido_id }
            }"
            class="btn-shine rounded-xl border border-hospital-border bg-hospital-primary
                   px-3 py-2 text-sm text-hospital-accent transition-all duration-200
                   hover:-translate-y-0.5 hover:border-hospital-accent/60 hover:bg-hospital-soft"
          >
            Modificar
          </RouterLink>

          <button
            v-if="puedeEliminar && puedeModificarPedido(item.pedido)"
            type="button"
            :disabled="deleting"
            class="btn-shine rounded-xl border border-red-600/70 bg-red-950/20
                   px-3 py-2 text-sm text-red-400 transition-all duration-200
                   hover:-translate-y-0.5 hover:border-red-500 hover:bg-red-950/40 disabled:opacity-50"
            @click="$emit('delete', item.pedido)"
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

    <!-- Vista escritorio -->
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
            v-for="item in items"
            :key="item.pedido.pedido_id"
            class="cursor-pointer transition-colors duration-200 hover:bg-hospital-soft/80"
            @click="$emit('view', item.pedido.pedido_id)"
          >
            <td class="py-4 px-5 font-mono text-hospital-muted">
              #{{ item.pedido.pedido_id }}
            </td>

            <td class="py-4 px-5 font-medium text-hospital-strong">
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

            <td class="py-4 px-5 text-right" @click.stop>
              <div class="flex min-w-max justify-end gap-2">
                <button
                  type="button"
                  :aria-label="`Ver detalle del pedido ${item.pedido.pedido_id}`"
                  class="btn-shine rounded-xl border border-hospital-border bg-hospital-primary
                         px-3 py-2 text-hospital-accent transition-all duration-200
                         hover:-translate-y-0.5 hover:border-hospital-accent/60 hover:bg-hospital-soft
                         hover:shadow-sm active:scale-[0.98] disabled:opacity-50"
                  :disabled="loading"
                  @click="$emit('view', item.pedido.pedido_id)"
                >
                  Ver
                </button>

                <RouterLink
                  v-if="puedeEditar && puedeModificarPedido(item.pedido)"
                  :to="{
                    name: 'request-edit',
                    params: { id: item.pedido.pedido_id }
                  }"
                  class="btn-shine rounded-xl border border-hospital-border bg-hospital-primary
                         px-3 py-2 text-hospital-accent transition-all duration-200
                         hover:-translate-y-0.5 hover:border-hospital-accent/60 hover:bg-hospital-soft
                         hover:shadow-sm active:scale-[0.98]"
                >
                  Modificar
                </RouterLink>

                <button
                  v-if="puedeEliminar && puedeModificarPedido(item.pedido)"
                  type="button"
                  :disabled="deleting"
                  class="btn-shine rounded-xl border border-red-600/70 bg-red-950/20
                         px-3 py-2 text-red-400 transition-all duration-200
                         hover:-translate-y-0.5 hover:border-red-500 hover:bg-red-950/40
                         hover:shadow-sm active:scale-[0.98] disabled:opacity-50"
                  @click="$emit('delete', item.pedido)"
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
  </div>
</template>

<script setup>
import { formatoCorto, vencioCortePedido } from '../../utils/fechas'

const props = defineProps({
  items: {
    type: Array,
    default: () => []
  },
  loading: {
    type: Boolean,
    default: false
  },
  deleting: {
    type: Boolean,
    default: false
  },
  puedeEditar: {
    type: Boolean,
    default: false
  },
  puedeEliminar: {
    type: Boolean,
    default: false
  },
  horarioCorte: {
    type: String,
    default: ''
  },
  ahora: {
    type: Date,
    default: () => new Date()
  }
})

defineEmits(['view', 'delete'])

function corteVencido(fecha) {
  return props.horarioCorte
    ? vencioCortePedido(fecha, props.horarioCorte, props.ahora)
    : false
}

function puedeModificarPedido(pedido) {
  return pedido.estado === 'Confirmado' &&
    props.horarioCorte &&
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
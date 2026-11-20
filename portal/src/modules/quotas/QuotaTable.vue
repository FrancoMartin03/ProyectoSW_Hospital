<template>
  <section class="bg-hospital-secondary border border-hospital-border rounded-2xl shadow-xl overflow-hidden" :aria-busy="loading">
    <!-- Primero se muestran carga, error o vacío; la tabla usa la lista del store. -->
    <div v-if="loading" role="status" class="p-12 text-center text-hospital-subtle">
      <i class="bi bi-arrow-repeat mr-2" aria-hidden="true"></i> Cargando cupos…
    </div>
    <div v-else-if="error" role="alert" class="p-8 text-center space-y-3">
      <p class="text-hospital-strong">{{ error }}</p>
      <button type="button" class="text-hospital-accent underline cursor-pointer" @click="$emit('retry')">Reintentar</button>
    </div>
    <div v-else-if="items.length === 0" class="p-12 text-center">
      <i class="bi bi-inbox text-3xl text-hospital-muted" aria-hidden="true"></i>
      <p class="font-semibold text-hospital-strong mt-3">No hay cupos para mostrar</p>
      <p class="text-hospital-subtle text-sm mt-1">Probá cambiando los filtros.</p>
    </div>
    <template v-else>
      <!-- Vista de tarjetas (móvil) -->
      <div class="block md:hidden p-4 space-y-3">
        <article
          v-for="cuota in items"
          :key="cuota.id"
          class="bg-hospital-primary border border-hospital-border rounded-xl p-4 shadow-md space-y-3"
        >
          <div class="flex items-start justify-between gap-3 border-b border-hospital-border/60 pb-2.5">
            <div>
              <span class="font-mono text-xs text-hospital-muted">#{{ cuota.id }}</span>
              <h3 class="text-base font-bold text-hospital-strong m-0">{{ sectorName(cuota.sector_id) }}</h3>
            </div>
            <span class="inline-block px-3 py-1 rounded-full bg-hospital-soft border border-hospital-border text-xs text-hospital-accent shrink-0">
              {{ cuota.tipoComida }}
            </span>
          </div>

          <div class="flex items-center justify-between text-sm">
            <span class="text-hospital-subtle">Cantidad</span>
            <span class="font-semibold text-hospital-strong tabular-nums text-base">{{ cuota.cupo_maximo }}</span>
          </div>

          <div v-if="canEdit || canDelete" class="flex flex-wrap justify-end gap-2 border-t border-hospital-border/60 pt-3">
            <button v-if="canEdit" type="button" :aria-label="`Editar cupo ${cuota.id}`" @click="$emit('edit', cuota)"
              :disabled="disableEdit"
              class="btn-edit-shine relative overflow-hidden rounded-xl border border-hospital-border px-3 py-2 text-xs font-semibold text-hospital-accent hover:border-hospital-accent hover:bg-hospital-accent hover:text-hospital-on-accent hover:shadow-md hover:shadow-hospital-accent/25 transition-all cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed">
              Editar
            </button>
            <button v-if="canDelete" type="button"
              :disabled="deleting"
              class="btn-delete-fx btn-delete-shine relative overflow-hidden rounded-xl border border-red-600 px-3 py-2 text-xs font-semibold text-red-500 hover:bg-red-600 hover:text-white hover:border-red-500 hover:shadow-md hover:shadow-red-600/25 active:scale-95 transition-all cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
              @click="$emit('delete', cuota)">
              Eliminar
            </button>
          </div>
        </article>
      </div>

      <!-- Vista de tabla (escritorio) -->
      <div class="hidden md:block overflow-x-auto">
        <table class="w-full text-left border-collapse">
          <caption class="sr-only">Cupos asignados por sector y comida</caption>
          <thead>
            <tr class="bg-hospital-primary text-xs uppercase tracking-wider text-hospital-accent border-b border-hospital-border">
              <th scope="col" class="py-4 px-5 font-bold">ID</th>
              <th scope="col" class="py-4 px-5 font-bold">Sector</th>
              <th scope="col" class="py-4 px-5 font-bold">Comida</th>
              <th scope="col" class="py-4 px-5 font-bold text-right">Cantidad</th>
              <th v-if="canEdit || canDelete" scope="col" class="py-4 px-5 font-bold text-right">Acciones</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-hospital-border text-sm">
            <tr v-for="cuota in items" :key="cuota.id" class="hover:bg-hospital-soft transition-colors">
              <td class="py-4 px-5 font-mono text-hospital-muted">#{{ cuota.id }}</td>
              <td class="py-4 px-5 font-semibold text-hospital-strong">{{ sectorName(cuota.sector_id) }}</td>
              <td class="py-4 px-5">
                <span class="inline-block px-3 py-1 rounded-full bg-hospital-soft border border-hospital-border text-hospital-accent">
                  {{ cuota.tipoComida }}
                </span>
              </td>
              <td class="py-4 px-5 text-right font-semibold text-hospital-strong tabular-nums">{{ cuota.cupo_maximo }}</td>
              <td v-if="canEdit || canDelete" class="py-4 px-5 text-right">
                <button v-if="canEdit" type="button" :aria-label="`Editar cupo ${cuota.id}`" @click="$emit('edit', cuota)"
                  :disabled="disableEdit"
                  class="btn-edit-shine relative overflow-hidden rounded-xl border border-hospital-border px-3 py-2 text-hospital-accent hover:border-hospital-accent hover:bg-hospital-accent hover:text-hospital-on-accent hover:shadow-md hover:shadow-hospital-accent/25 transition-all cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed">
                  Editar
                </button>
                <button v-if="canDelete" type="button"
                  :disabled="deleting"
                  class="btn-delete-fx btn-delete-shine relative overflow-hidden ml-2 rounded-xl border border-red-600 px-3 py-2 text-red-500 hover:bg-red-600 hover:text-white hover:border-red-500 hover:shadow-md hover:shadow-red-600/25 active:scale-95 transition-all cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed"
                  @click="$emit('delete', cuota)">
                  Eliminar
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>

    <PaginationComponent
      :current-page="currentPage"
      :total-pages="totalPages"
      :per-page="perPage"
      :disabled="loading"
      aria-label="Paginación de cupos"
      @page-change="$emit('page-change', $event)"
      @per-page-change="$emit('update:per-page', $event)"
    />
  </section>
</template>

<script setup>
import PaginationComponent from '../../components/common/PaginationComponent.vue';

defineProps({
  items: { type: Array, default: () => [] },
  loading: Boolean,
  error: { type: String, default: '' },
  total: { type: Number, default: 0 },
  currentPage: { type: Number, required: true },
  totalPages: { type: Number, required: true },
  perPage: { type: Number, required: true },
  canEdit: Boolean,
  canDelete: Boolean,
  disableEdit: Boolean,
  deleting: Boolean,
  sectorName: { type: Function, required: true },
});

defineEmits(['retry', 'edit', 'delete', 'update:per-page', 'page-change']);
</script>

<style scoped>
.btn-edit-shine::before,
.btn-delete-shine::before {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(120deg, transparent 25%, rgba(255, 255, 255, 0.45) 50%, transparent 75%);
  transform: translateX(-140%);
  transition: transform 0.65s ease;
  pointer-events: none;
}

.btn-edit-shine:hover:not(:disabled)::before,
.btn-delete-shine:hover:not(:disabled)::before {
  transform: translateX(140%);
}

.btn-delete-fx:hover:not(:disabled) {
  animation: deleteNudge 0.36s ease;
}

@keyframes deleteNudge {
  0%, 100% { transform: translateY(-2px) translateX(0); }
  25% { transform: translateY(-2px) translateX(-2.5px); }
  75% { transform: translateY(-2px) translateX(2.5px); }
}

@media (prefers-reduced-motion: reduce) {
  .btn-edit-shine::before,
  .btn-delete-shine::before,
  .btn-delete-fx:hover:not(:disabled) {
    animation: none !important;
    transition: none !important;
    transform: none !important;
  }
  .btn-edit-shine::before,
  .btn-delete-shine::before {
    display: none;
  }
}
</style>
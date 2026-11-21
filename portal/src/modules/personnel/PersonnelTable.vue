<!-- src/modules/personnel/PersonnelTable.vue -->
<template>
  <section class="anim-rise bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-2xl shadow-xl overflow-hidden" style="--d: 180ms">

    <!-- VISTA DE TABLA (para version de escritorio) -->
    <div class="hidden md:block overflow-x-auto">
      <table class="w-full text-left border-collapse">
        <thead>
          <tr class="bg-hospital-primary/80 text-xs uppercase tracking-wider text-hospital-accent border-b border-hospital-border">
            <th class="py-3.5 px-4 pl-6 font-bold">DNI</th>
            <th class="py-3.5 px-4 font-bold">Nombre Completo</th>
            <th class="py-3.5 px-4 font-bold">Tipo de Personal</th>
            <th class="py-3.5 px-4 font-bold">Sector</th>
            <th class="py-3.5 px-4 font-bold">Tipo de Menú</th>
            <th class="py-3.5 px-4 font-bold">Estado</th>
            <th class="py-3.5 px-4 pr-6 text-right font-bold">Acciones</th>
          </tr>
        </thead>
        <TransitionGroup tag="tbody" name="row" appear class="divide-y divide-hospital-border/40 text-sm">
          <tr
            v-for="(persona, index) in items"
            :key="persona.dni"
            :style="{ '--i': index }"
            class="row-fx hover:bg-hospital-accent/5 transition-all duration-150 cursor-pointer group"
            @click="$emit('view', persona)"
          >
            <td class="py-3.5 px-4 pl-6 font-mono font-bold text-hospital-strong group-hover:text-hospital-accent transition-colors">{{ persona.dni }}</td>
            <td class="name-cell py-3.5 px-4 font-semibold text-hospital-strong">{{ persona.nombreCompleto }}</td>
            <td class="py-3.5 px-4">
              <span class="badge-fx inline-block px-3 py-1 rounded-full text-xs font-semibold bg-hospital-soft text-hospital-accent border border-hospital-border">
                {{ persona.tipoPersona || '-' }}
              </span>
            </td>
            <td class="py-3 px-4 text-hospital-subtle font-medium">{{ persona.sector }}</td>
            <td class="py-3 px-4 text-hospital-subtle font-medium">{{ persona.tipoMenu || '-' }}</td>
            <td class="py-3.5 px-4">
              <span v-if="persona.activo" class="badge-fx inline-block px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-950/80 light:bg-emerald-100 text-emerald-400 light:text-emerald-700 border border-emerald-800 light:border-emerald-300 shadow-sm">Activo</span>
              <span v-else class="badge-fx inline-block px-2.5 py-0.5 rounded-full text-xs font-semibold bg-red-950/80 light:bg-red-100 text-red-400 light:text-red-600 border border-red-800 light:border-red-300 shadow-sm">Inactivo</span>
            </td>
            <td class="py-3.5 px-4 pr-6 text-right" @click.stop>
              <div class="inline-flex items-center gap-2">
                <button
                  v-if="canEdit"
                  type="button"
                  class="icon-btn icon-btn-edit p-2 text-hospital-accent bg-hospital-primary border border-hospital-border hover:bg-hospital-border rounded-xl transition-all shadow-sm cursor-pointer active:scale-90"
                  @click="$emit('edit', persona)"
                  title="Editar"
                >
                  <i class="bi bi-pencil text-sm"></i>
                </button>

                <button
                  v-if="canDelete"
                  type="button"
                  class="icon-btn icon-btn-del p-2 text-red-400 light:text-red-600 bg-hospital-primary border border-red-900/40 light:border-red-300 hover:bg-red-950/50 light:hover:bg-red-50 rounded-xl transition-all shadow-sm cursor-pointer active:scale-90"
                  @click="$emit('delete', persona)"
                  title="Eliminar"
                >
                  <i class="bi bi-trash-fill text-sm"></i>
                </button>
              </div>
            </td>
          </tr>

          <tr v-if="items.length === 0" key="empty" class="empty-row">
            <td colspan="7" class="text-center py-10 text-hospital-muted italic">
              No se encontraron registros de personal con los filtros aplicados.
            </td>
          </tr>
        </TransitionGroup>
      </table>
    </div>

    <!-- VISTA DE TARJETAS para version movil -->
    <TransitionGroup tag="div" name="card" appear class="block md:hidden p-4 space-y-3">
      <div
        v-for="(persona, index) in items"
        :key="persona.dni"
        :style="{ '--i': index }"
        class="card-fx bg-hospital-primary border border-hospital-border rounded-xl p-4 shadow-md space-y-3 relative active:border-hospital-accent transition-all"
        @click="$emit('view', persona)"
      >
        <div class="flex justify-between items-start gap-2">
          <div>
            <span class="text-xs font-mono text-hospital-accent font-bold">DNI: {{ persona.dni }}</span>
            <h4 class="text-hospital-strong font-bold text-base m-0 mt-0.5">{{ persona.nombreCompleto }}</h4>
          </div>
          <div>
            <span v-if="persona.activo" class="inline-block px-2.5 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-950 light:bg-emerald-100 text-emerald-400 light:text-emerald-700 border border-emerald-800 light:border-emerald-300">Activo</span>
            <span v-else class="inline-block px-2.5 py-0.5 rounded-full text-[10px] font-semibold bg-red-950 light:bg-red-100 text-red-400 light:text-red-600 border border-red-800 light:border-red-300">Inactivo</span>
          </div>
        </div>

        <div class="grid grid-cols-2 gap-2 text-xs pt-2 border-t border-hospital-border/60">
          <div>
            <span class="text-hospital-muted block">Tipo de Personal:</span>
            <span class="text-hospital-strong font-medium">{{ persona.tipoPersona || '-' }}</span>
          </div>
          <div>
            <span class="text-hospital-muted block">Sector:</span>
            <span class="text-hospital-strong font-medium truncate">{{ persona.sector }}</span>
          </div>
          <div class="col-span-2 pt-1">
            <span class="text-hospital-muted block">Tipo de Menú:</span>
            <span class="text-hospital-strong font-medium">{{ persona.tipoMenu || '-' }}</span>
          </div>
        </div>

        <div class="flex justify-end gap-2 pt-2 border-t border-hospital-border/60" @click.stop>
          <button
            v-if="canEdit"
            type="button"
            class="icon-btn icon-btn-edit px-3 py-1 text-xs font-medium text-hospital-accent border border-hospital-border rounded-lg hover:bg-hospital-border/40 cursor-pointer flex items-center gap-1"
            @click="$emit('edit', persona)"
          >
            <i class="bi bi-pencil"></i> Editar
          </button>

          <button
            v-if="canDelete"
            type="button"
            class="icon-btn icon-btn-del px-3 py-1 text-xs font-medium text-red-400 light:text-red-600 border border-red-900/50 light:border-red-300 rounded-lg hover:bg-red-950/40 light:hover:bg-red-50 cursor-pointer flex items-center gap-1"
            @click="$emit('delete', persona)"
          >
            <i class="bi bi-trash-fill"></i> Baja
          </button>
        </div>
      </div>

      <div v-if="items.length === 0" key="empty" class="text-center py-6 text-hospital-muted text-sm">
        No se encontraron registros de personal.
      </div>
    </TransitionGroup>

    <!-- PAGINACIÓN REUTILIZABLE -->
    <PaginationComponent
      :current-page="currentPage"
      :total-pages="totalPages"
      :per-page="perPage"
      @page-change="$emit('page-change', $event)"
      @per-page-change="$emit('per-page-change', $event)"
    />

  </section>
</template>

<script setup>
import PaginationComponent from '../../components/common/PaginationComponent.vue';

defineProps({
  items: { type: Array, default: () => [] },
  currentPage: { type: Number, required: true },
  totalPages: { type: Number, required: true },
  perPage: { type: Number, required: true },
  canEdit: { type: Boolean, default: false },
  canDelete: { type: Boolean, default: false }
});

defineEmits(['view', 'edit', 'delete', 'page-change', 'per-page-change']);
</script>

<style scoped>
@keyframes rise {
  from { opacity: 0; transform: translateY(18px) scale(0.985); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}

.anim-rise {
  animation: rise 0.6s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  animation-delay: var(--d, 0ms);
}

/* Botones de acción */
.icon-btn {
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), background-color 0.2s, border-color 0.2s, box-shadow 0.2s;
}
.icon-btn:hover { transform: translateY(-2px) scale(1.08); }
.icon-btn:active { transform: scale(0.88); }
.icon-btn-edit:hover { box-shadow: 0 0 0 3px color-mix(in srgb, var(--accent) 15%, transparent); }
.icon-btn-del:hover  { box-shadow: 0 0 0 3px rgba(248, 113, 113, 0.15); }
.icon-btn i { display: inline-block; }
.icon-btn-edit:hover i { animation: pencilWrite 0.6s ease; }
.icon-btn-del:hover i  { animation: shake 0.5s ease; }

@keyframes pencilWrite {
  0%, 100% { transform: rotate(0) translateX(0); }
  30% { transform: rotate(-18deg) translateX(-1px); }
  60% { transform: rotate(12deg) translateX(1px); }
}
@keyframes shake {
  0%, 100% { transform: translateX(0) rotate(0); }
  20% { transform: translateX(-2px) rotate(-10deg); }
  40% { transform: translateX(2px) rotate(10deg); }
  60% { transform: translateX(-2px) rotate(-6deg); }
  80% { transform: translateX(2px) rotate(6deg); }
}

/* Filas de la tabla */
.row-enter-active {
  animation: rowIn 0.45s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  animation-delay: calc(var(--i, 0) * 45ms);
}
.row-leave-active { display: none; }

@keyframes rowIn {
  from { opacity: 0; transform: translateX(-16px); }
  to   { opacity: 1; transform: translateX(0); }
}

.row-fx td:first-child { transition: box-shadow 0.25s ease; }
.row-fx:hover td:first-child { box-shadow: inset 3px 0 0 var(--accent); }
.row-fx .name-cell { transition: transform 0.25s ease; }
.row-fx:hover .name-cell { transform: translateX(3px); }
.row-fx:active { background-color: color-mix(in srgb, var(--accent) 10%, transparent); }

.badge-fx { transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.25s; }
.row-fx:hover .badge-fx { transform: scale(1.08); }

.empty-row { animation: rowIn 0.5s ease backwards; }

/* Tarjetas móviles */
.card-enter-active {
  animation: cardIn 0.5s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  animation-delay: calc(var(--i, 0) * 70ms);
}
.card-leave-active { display: none; }

@keyframes cardIn {
  from { opacity: 0; transform: translateY(20px) scale(0.96); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}

.card-fx { transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease; }
.card-fx:active { transform: scale(0.98); box-shadow: 0 0 0 3px color-mix(in srgb, var(--accent) 12%, transparent); }

/* Accesibilidad */
@media (prefers-reduced-motion: reduce) {
  .anim-rise, .row-enter-active, .card-enter-active, .empty-row,
  .icon-btn:hover i { animation: none !important; }
  .icon-btn, .card-fx, .row-fx .name-cell { transition: none; }
  .icon-btn:hover, .row-fx:hover .name-cell { transform: none; }
}
</style>
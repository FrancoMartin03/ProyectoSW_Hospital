<template>
  <footer class="flex flex-col items-center justify-between gap-3 border-t border-hospital-border bg-hospital-primary/70 px-4 py-3.5 sm:flex-row sm:px-5">
    <div class="flex flex-wrap items-center justify-center gap-2 text-xs">
      <label class="flex items-center gap-2 font-medium text-hospital-subtle">
        Mostrar:
        <select
          class="cursor-pointer rounded-xl border border-hospital-border bg-hospital-primary px-3 py-1.5 text-xs text-hospital-strong transition-all hover:border-hospital-accent/50 focus:border-hospital-accent focus:outline-none focus:ring-2 focus:ring-hospital-accent/20"
          :value="perPage"
          :disabled="disabled"
          aria-label="Registros por página"
          @change="changePerPage"
        >
          <option v-for="option in perPageOptions" :key="option" :value="option">
            {{ option }}
          </option>
        </select>
      </label>
      <span class="text-hospital-muted">registros</span>
    </div>

    <nav v-if="totalPages > 1" :aria-label="ariaLabel">
      <ul class="m-0 flex list-none items-center gap-1">
        <li>
          <button
            type="button"
            class="page-btn rounded-xl border border-hospital-border bg-hospital-primary px-2.5 py-1.5 text-xs font-medium text-hospital-strong transition-all hover:bg-hospital-border/60 disabled:cursor-not-allowed disabled:opacity-40 sm:px-3"
            :disabled="disabled || currentPage <= 1"
            aria-label="Página anterior"
            @click="changePage(currentPage - 1)"
          >
            <i class="bi bi-chevron-left sm:mr-1" aria-hidden="true"></i>
            <span class="hidden sm:inline">Anterior</span>
          </button>
        </li>
        <li v-for="page in pageItems" :key="page">
          <span
            v-if="typeof page !== 'number'"
            class="px-1 text-xs text-hospital-muted"
            aria-hidden="true"
          >
            …
          </span>
          <button
            v-else
            type="button"
            class="page-btn min-w-8 rounded-xl border px-2 py-1.5 text-xs font-bold transition-all active:scale-95"
            :class="page === currentPage
              ? 'page-active border-hospital-accent bg-hospital-accent text-hospital-on-accent shadow-sm'
              : 'border-hospital-border bg-hospital-primary text-hospital-strong hover:bg-hospital-border/60'"
            :disabled="disabled"
            :aria-label="`Ir a la página ${page}`"
            :aria-current="page === currentPage ? 'page' : undefined"
            @click="changePage(page)"
          >
            {{ page }}
          </button>
        </li>
        <li>
          <button
            type="button"
            class="page-btn rounded-xl border border-hospital-border bg-hospital-primary px-2.5 py-1.5 text-xs font-medium text-hospital-strong transition-all hover:bg-hospital-border/60 disabled:cursor-not-allowed disabled:opacity-40 sm:px-3"
            :disabled="disabled || currentPage >= totalPages"
            aria-label="Página siguiente"
            @click="changePage(currentPage + 1)"
          >
            <span class="hidden sm:inline">Siguiente</span>
            <i class="bi bi-chevron-right sm:ml-1" aria-hidden="true"></i>
          </button>
        </li>
      </ul>
    </nav>
  </footer>
</template>

<script setup>
import { computed } from 'vue';
import { useConfigStore } from '../../stores/configStore';

const props = defineProps({
  currentPage: { type: Number, default: 1 },
  totalPages: { type: Number, default: 1 },
  perPage: { type: Number, default: () => useConfigStore().perPage || 10 },
  totalItems: { type: Number, default: 0 },
  perPageOptions: { type: Array, default: () => [5, 10, 15, 20, 25] },
  ariaLabel: { type: String, default: 'Paginación' },
  disabled: { type: Boolean, default: false }
});

const emit = defineEmits(['page-change', 'per-page-change']);

// Muestra las paginas totales (maximo 7) y para más de 7 agrega elipsis al inicio y al final
const pageItems = computed(() => {
  const total = Math.max(1, Math.trunc(props.totalPages));
  const current = Math.min(Math.max(1, props.currentPage), total);
  if (total <= 7) return Array.from({ length: total }, (_, index) => index + 1);

  const firstVisible = Math.max(2, Math.min(current - 1, total - 3));
  const lastVisible = firstVisible + 2;
  const pages = [1];

  if (firstVisible > 2) pages.push('start-ellipsis');
  for (let page = firstVisible; page <= lastVisible; page += 1) pages.push(page);
  if (lastVisible < total - 1) pages.push('end-ellipsis');
  pages.push(total);

  return pages;
});

//Funciones para cambiar página y para cambiar elementos por página visibles

function changePage(page) {
  if (page < 1 || page > props.totalPages || page === props.currentPage || props.disabled) return;
  emit('page-change', page);
}

function changePerPage(event) {
  const perPage = Number(event.target.value);
  if (Number.isInteger(perPage) && props.perPageOptions.includes(perPage)) {
    emit('per-page-change', perPage);
  }
}
</script>

<!--Estilos para los botones de paginación-->
<style scoped>
.page-btn i {
  display: inline-block;
  transition: transform 0.2s ease;
}

.page-btn:hover:not(:disabled) {
  transform: translateY(-2px);
}

.page-btn:hover:not(:disabled) .bi-chevron-left {
  transform: translateX(-3px);
}

.page-btn:hover:not(:disabled) .bi-chevron-right {
  transform: translateX(3px);
}

.page-active {
  animation: page-pop 0.45s cubic-bezier(0.34, 1.56, 0.64, 1);
}

@keyframes page-pop {
  0% { transform: scale(0.7); }
  100% { transform: scale(1); }
}

@media (prefers-reduced-motion: reduce) {
  .page-btn,
  .page-btn i,
  .page-active {
    animation: none;
    transition: none;
  }
}
</style>

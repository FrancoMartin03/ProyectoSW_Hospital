<template>
  <form
    class="anim-rise grid grid-cols-1 gap-4 rounded-2xl border
           border-hospital-border bg-hospital-secondary/90 backdrop-blur-md p-5 shadow-xl
           sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6
           transition-all duration-300 hover:border-hospital-accent/30"
    style="--d: 90ms"
    @submit.prevent="emit('filter')"
  >
    <div>
      <label for="request-start" class="mb-2 block text-xs font-semibold uppercase tracking-wider text-hospital-subtle">
        Desde
      </label>

      <input
        id="request-start"
        type="date"
        :value="filters.fechainicio"
        :disabled="loading"
        class="w-full rounded-xl border border-hospital-border
               bg-hospital-primary px-3 py-2 text-sm text-hospital-strong
               transition-all focus:border-hospital-accent focus:outline-none focus:ring-2 focus:ring-hospital-accent/20"
        @input="actualizarCampo('fechainicio', $event.target.value)"
      >
    </div>

    <div>
      <label for="request-end" class="mb-2 block text-xs font-semibold uppercase tracking-wider text-hospital-subtle">
        Hasta
      </label>

      <input
        id="request-end"
        type="date"
        :value="filters.fechafin"
        :disabled="loading"
        class="w-full rounded-xl border border-hospital-border
               bg-hospital-primary px-3 py-2 text-sm text-hospital-strong
               transition-all focus:border-hospital-accent focus:outline-none focus:ring-2 focus:ring-hospital-accent/20"
        @input="actualizarCampo('fechafin', $event.target.value)"
      >
    </div>

    <div>
      <label for="request-status" class="mb-2 block text-xs font-semibold uppercase tracking-wider text-hospital-subtle">
        Estado
      </label>

      <select
        id="request-status"
        :value="filters.estado"
        :disabled="loading"
        class="w-full rounded-xl border border-hospital-border
               bg-hospital-primary px-3 py-2 text-sm text-hospital-strong
               transition-all focus:border-hospital-accent focus:outline-none focus:ring-2 focus:ring-hospital-accent/20"
        @change="actualizarCampo('estado', $event.target.value)"
      >
        <option value="">Todos los estados</option>
        <option value="Confirmado">Confirmado</option>
        <option value="Autorizado">Autorizado</option>
        <option value="Rechazado">Rechazado</option>
      </select>
    </div>

    <div>
      <label for="request-meal" class="mb-2 block text-xs font-semibold uppercase tracking-wider text-hospital-subtle">
        Comida
      </label>

      <select
        id="request-meal"
        :value="filters.tipo_comida"
        :disabled="loading"
        class="w-full rounded-xl border border-hospital-border
               bg-hospital-primary px-3 py-2 text-sm text-hospital-strong
               transition-all focus:border-hospital-accent focus:outline-none focus:ring-2 focus:ring-hospital-accent/20"
        @change="actualizarCampo('tipo_comida', $event.target.value)"
      >
        <option value="">Todas las comidas</option>
        <option
          v-for="comida in comidas"
          :key="comida"
          :value="comida"
        >
          {{ comida }}
        </option>
      </select>
    </div>

    <div>
      <label for="request-menu" class="mb-2 block text-xs font-semibold uppercase tracking-wider text-hospital-subtle">
        Menú
      </label>

      <select
        id="request-menu"
        :value="filters.tipo_menu"
        :disabled="loading"
        class="w-full rounded-xl border border-hospital-border
               bg-hospital-primary px-3 py-2 text-sm text-hospital-strong
               transition-all focus:border-hospital-accent focus:outline-none focus:ring-2 focus:ring-hospital-accent/20"
        @change="actualizarCampo('tipo_menu', $event.target.value)"
      >
        <option value="">Todos los menús</option>
        <option
          v-for="menu in menus"
          :key="menu"
          :value="menu"
        >
          {{ menu }}
        </option>
      </select>
    </div>

    <div class="flex items-end gap-2">
      <button
        type="submit"
        :disabled="loading"
        class="btn-fx btn-shine relative overflow-hidden flex-1 rounded-xl bg-hospital-accent px-4 py-2
               text-sm font-semibold text-hospital-on-accent shadow-md transition-all
               hover:bg-hospital-accent-hover disabled:opacity-50 cursor-pointer flex items-center justify-center gap-1.5"
      >
        <i class="bi bi-funnel-fill text-xs"></i>
        <span>Filtrar</span>
      </button>

      <button
        type="button"
        :disabled="loading"
        class="btn-fx rounded-xl border border-hospital-border bg-hospital-primary px-3.5 py-2
               text-sm text-hospital-subtle hover:text-hospital-strong hover:border-hospital-accent/50
               transition-all disabled:opacity-50 cursor-pointer"
        @click="emit('reset')"
      >
        Limpiar
      </button>
    </div>
  </form>
</template>

<script setup>
const props = defineProps({
  filters: {
    type: Object,
    required: true
  },
  loading: Boolean
})

const emit = defineEmits(['update:filters', 'filter', 'reset'])

const comidas = ['Desayuno', 'Almuerzo', 'Merienda', 'Cena']
const menus = ['General', 'Vegetariano', 'Celiaco']

function actualizarCampo(campo, valor) {
  emit('update:filters', {
    ...props.filters,
    [campo]: valor
  })
}
</script>

<style scoped>
@keyframes rise {
  from { opacity: 0; transform: translateY(16px) scale(0.985); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}
.anim-rise {
  animation: rise 0.55s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  animation-delay: var(--d, 0ms);
}

.btn-fx {
  transition: transform 0.22s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s, background-color 0.2s, border-color 0.2s;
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
  .anim-rise { animation: none !important; }
  .btn-fx { transition: none; }
  .btn-fx:hover:not(:disabled) { transform: none; }
  .btn-shine::before { display: none; }
}
</style>
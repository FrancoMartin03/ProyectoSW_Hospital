<template>
  <form
    class="grid grid-cols-1 gap-4 rounded-2xl border
           border-hospital-border bg-hospital-secondary p-5
           sm:grid-cols-2 lg:grid-cols-3"
    @submit.prevent="emit('filter')"
  >
    <div>
      <label for="request-start" class="mb-2 block text-sm font-medium">
        Desde
      </label>

      <input
        id="request-start"
        type="date"
        :value="filters.fechainicio"
        :disabled="loading"
        class="w-full rounded-xl border border-hospital-border
               bg-hospital-primary px-3 py-2 text-hospital-strong"
        @input="actualizarCampo('fechainicio', $event.target.value)"
      >
    </div>

    <div>
      <label for="request-end" class="mb-2 block text-sm font-medium">
        Hasta
      </label>

      <input
        id="request-end"
        type="date"
        :value="filters.fechafin"
        :disabled="loading"
        class="w-full rounded-xl border border-hospital-border
               bg-hospital-primary px-3 py-2 text-hospital-strong"
        @input="actualizarCampo('fechafin', $event.target.value)"
      >
    </div>

    <div>
      <label for="request-status" class="mb-2 block text-sm font-medium">
        Estado
      </label>

      <select
        id="request-status"
        :value="filters.estado"
        :disabled="loading"
        class="w-full rounded-xl border border-hospital-border
               bg-hospital-primary px-3 py-2 text-hospital-strong"
        @change="actualizarCampo('estado', $event.target.value)"
      >
        <option value="">Todos los estados</option>
        <option value="Confirmado">Confirmado</option>
        <option value="Autorizado">Autorizado</option>
        <option value="Rechazado">Rechazado</option>
      </select>
    </div>

    <div>
      <label for="request-meal" class="mb-2 block text-sm font-medium">
        Comida
      </label>

      <select
        id="request-meal"
        :value="filters.tipo_comida"
        :disabled="loading"
        class="w-full rounded-xl border border-hospital-border
               bg-hospital-primary px-3 py-2 text-hospital-strong"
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
      <label for="request-menu" class="mb-2 block text-sm font-medium">
        Menú
      </label>

      <select
        id="request-menu"
        :value="filters.tipo_menu"
        :disabled="loading"
        class="w-full rounded-xl border border-hospital-border
               bg-hospital-primary px-3 py-2 text-hospital-strong"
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
        class="rounded-xl bg-hospital-accent px-4 py-2
               font-semibold text-hospital-on-accent disabled:opacity-50"
      >
        Filtrar
      </button>

      <button
        type="button"
        :disabled="loading"
        class="rounded-xl border border-hospital-border px-4 py-2
               text-hospital-subtle disabled:opacity-50"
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
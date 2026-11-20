<template>
  <dialog
    ref="dialogo"
    class="m-auto w-[calc(100%_-_2rem)] max-w-md
           border-0 bg-transparent p-0"
    aria-labelledby="delete-request-title"
    @cancel.prevent="cerrar"
  >
    <section
      class="rounded-2xl border border-hospital-border
             bg-hospital-secondary p-6 text-hospital-text"
    >
      <h2
        id="delete-request-title"
        class="text-lg font-bold text-hospital-strong"
      >
        Eliminar pedido
      </h2>

      <p class="mt-3">
        ¿Querés eliminar el pedido
        <strong>#{{ request?.pedido_id }}</strong>
        del {{ request?.fecha ? formatoCorto(request.fecha) : '' }}?
      </p>

      <p class="mt-2 text-sm text-hospital-muted">
        Esta acción no se puede deshacer.
      </p>

      <p
        v-if="error"
        role="alert"
        class="mt-3 text-red-500"
      >
        {{ error }}
      </p>

      <div
        class="mt-6 flex flex-col-reverse gap-3
               sm:flex-row sm:justify-end"
      >
        <button
          type="button"
          autofocus
          :disabled="deleting"
          class="rounded-xl border border-hospital-border
                 px-4 py-2 disabled:opacity-50"
          @click="cerrar"
        >
          Cancelar
        </button>

        <button
          type="button"
          :disabled="deleting"
          class="rounded-xl bg-red-600 px-4 py-2
                 text-white disabled:opacity-50"
          @click="emit('confirm')"
        >
          {{ deleting ? 'Eliminando…' : 'Eliminar' }}
        </button>
      </div>
    </section>
  </dialog>
</template>

<script setup>
import { nextTick, onBeforeUnmount, ref, watch } from 'vue'
import { formatoCorto } from '../../utils/fechas'

const props = defineProps({
  isOpen: Boolean,
  request: {
    type: Object,
    default: null
  },
  deleting: Boolean,
  error: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['close', 'confirm'])
const dialogo = ref(null)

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
  if (!props.deleting) {
    emit('close')
  }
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

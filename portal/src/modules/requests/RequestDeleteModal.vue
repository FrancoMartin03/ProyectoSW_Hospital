<template>
  <dialog
    ref="dialogo"
    class="modal-dialog m-auto w-[calc(100%_-_2rem)] max-w-md
           border-0 bg-transparent p-0"
    aria-labelledby="delete-request-title"
    @cancel.prevent="cerrar"
  >
    <section
      class="modal-card rounded-2xl border border-hospital-border
             bg-hospital-secondary p-6 text-hospital-text shadow-2xl"
    >
      <div class="flex items-center gap-3">
        <span class="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl border border-red-800/50 bg-red-950/50 text-red-400">
          <i class="bi bi-exclamation-triangle-fill text-lg"></i>
        </span>

        <h2
          id="delete-request-title"
          class="text-lg font-bold text-hospital-strong m-0"
        >
          Eliminar pedido
        </h2>
      </div>

      <p class="mt-4 text-sm">
        ¿Querés eliminar el pedido
        <strong class="text-hospital-strong">#{{ request?.pedido_id }}</strong>
        del <strong class="text-hospital-strong">{{ request?.fecha }}</strong>?
      </p>

      <p class="mt-1.5 text-sm text-hospital-muted">
        Esta acción no se puede deshacer.
      </p>

      <p
        v-if="error"
        role="alert"
        class="mt-3 text-sm text-red-500"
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
          class="btn-fx rounded-xl border border-hospital-border bg-hospital-primary
                 px-4 py-2 text-sm font-medium text-hospital-strong hover:border-hospital-accent/50 disabled:opacity-50 cursor-pointer"
          @click="cerrar"
        >
          Cancelar
        </button>

        <button
          type="button"
          :disabled="deleting"
          class="btn-fx rounded-xl bg-red-600 px-4 py-2 text-sm font-semibold
                 text-white shadow-md hover:bg-red-500 disabled:opacity-50 cursor-pointer flex items-center justify-center gap-2"
          @click="emit('confirm')"
        >
          <i v-if="deleting" class="bi bi-arrow-repeat animate-spin"></i>
          <span>{{ deleting ? 'Eliminando…' : 'Eliminar' }}</span>
        </button>
      </div>
    </section>
  </dialog>
</template>

<script setup>
import { nextTick, onBeforeUnmount, ref, watch } from 'vue'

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
.modal-dialog[open] .modal-card {
  animation: dialogPop 0.3s cubic-bezier(0.22, 1, 0.36, 1);
}

@keyframes dialogPop {
  from { opacity: 0; transform: translateY(14px) scale(0.95); }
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

.btn-fx {
  transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1), background-color 0.2s, border-color 0.2s;
}
.btn-fx:hover:not(:disabled) { transform: translateY(-1px); }
.btn-fx:active:not(:disabled) { transform: scale(0.96); }

@media (prefers-reduced-motion: reduce) {
  .modal-dialog[open] .modal-card, dialog::backdrop { animation: none; }
  .btn-fx { transition: none; }
}
</style>
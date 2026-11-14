<template>
  <dialog
    ref="dialogo"
    class="m-auto w-[calc(100%_-_2rem)] max-w-md border-0 bg-transparent p-0"
    aria-labelledby="delete-quota-title"
    @cancel.prevent="cerrar"
  >
    <section
      class="w-full max-w-md rounded-2xl border border-hospital-border bg-hospital-secondary p-6 text-hospital-text"
    >
      <h2
        id="delete-quota-title"
        class="text-lg font-bold text-hospital-strong"
      >
        Eliminar cupo
      </h2>

      <p class="mt-3">
        ¿Querés eliminar el cupo de {{ quota?.tipoComida }}?
        Esta acción no se puede deshacer.
      </p>

      <p v-if="error" role="alert" class="mt-3">
        {{ error }}
      </p>

      <div class="mt-6 flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
        <button
          type="button"
          :disabled="saving"
          class="rounded-xl border border-hospital-border px-4 py-2 disabled:opacity-50"
          autofocus
          @click="cerrar"
        >
          Cancelar
        </button>

        <button
          type="button"
          :disabled="saving"
          class="rounded-xl bg-red-600 px-4 py-2 text-white disabled:opacity-50"
          @click="emit('confirm')"
        >
          {{ saving ? 'Eliminando…' : 'Eliminar' }}
        </button>
      </div>
    </section>
  </dialog>
</template>
<script setup>
import { nextTick, onBeforeUnmount, ref, watch } from 'vue';

const props = defineProps({
  isOpen: Boolean,
  quota: { type: Object, default: null },
  saving: Boolean,
  error: { type: String, default: '' },
});

const emit = defineEmits(['close', 'confirm']);
const dialogo = ref(null);

// Abre o cierra el diálogo cuando la vista cambia isOpen.
watch(() => props.isOpen, async (abierto) => {
  if (abierto) {
    await nextTick();

    if (props.isOpen && dialogo.value && !dialogo.value.open) {
      dialogo.value.showModal();
    }
  } else {
    dialogo.value?.close();
  }
}, { immediate: true });

// Cancelar y Escape pasan por el mismo control.
function cerrar() {
  if (!props.saving) emit('close');
}

onBeforeUnmount(() => dialogo.value?.close());
</script>

<style scoped>
dialog::backdrop {
  background: rgb(0 0 0 / 60%);
}
</style>

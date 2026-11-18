<!-- src/components/common/ConfirmDialog.vue -->
<!-- Pregunta de confirmación antes de una acción. Mismo estilo que el ConfirmationModal
     de los otros módulos, pero con "Cancelar" y "Confirmar" (aquel solo tiene "Aceptar"). -->
<template>
  <Teleport to="body">
    <Transition name="modal-fade">
      <div v-if="isOpen" class="fixed inset-0 z-[60] flex items-center justify-center p-4 bg-hospital-overlay backdrop-blur-md" @click.self="$emit('cancel')">
        <div class="modal-container bg-hospital-secondary border border-hospital-border rounded-3xl shadow-2xl w-full max-w-md overflow-hidden text-hospital-text p-6 text-center space-y-4">
          <div
            class="w-16 h-16 mx-auto rounded-2xl flex items-center justify-center shadow-inner"
            :class="danger
              ? 'bg-red-950/80 light:bg-red-100 border border-red-800 light:border-red-300 text-red-400 light:text-red-600'
              : 'bg-hospital-soft border border-hospital-border text-hospital-accent'"
          >
            <i class="bi text-2xl" :class="danger ? 'bi-exclamation-triangle-fill' : 'bi-question-circle-fill'"></i>
          </div>

          <div class="space-y-1">
            <h3 class="text-hospital-strong font-bold text-xl tracking-tight">{{ title }}</h3>
            <p class="text-base text-hospital-subtle">{{ message }}</p>
          </div>

          <div class="pt-2 flex gap-2">
            <button
              type="button"
              class="flex-1 min-h-11 py-2.5 text-sm font-bold rounded-xl bg-hospital-primary border border-hospital-border text-hospital-strong hover:bg-hospital-border/50 transition-all cursor-pointer active:scale-95"
              @click="$emit('cancel')"
            >
              Cancelar
            </button>
            <button
              type="button"
              class="flex-1 min-h-11 py-2.5 text-sm font-bold rounded-xl transition-all cursor-pointer shadow-lg active:scale-95"
              :class="danger
                ? 'bg-red-600 text-white hover:bg-red-700 shadow-red-900/30'
                : 'bg-hospital-accent text-hospital-on-accent hover:bg-hospital-accent-hover shadow-hospital-accent/20'"
              @click="$emit('confirm')"
            >
              {{ confirmText }}
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
defineProps({
  isOpen: Boolean,
  title: { type: String, default: '¿Confirmar?' },
  message: { type: String, default: '' },
  confirmText: { type: String, default: 'Confirmar' },
  danger: { type: Boolean, default: false }
});

defineEmits(['confirm', 'cancel']);
</script>

<style scoped>
.modal-fade-enter-active,
.modal-fade-leave-active { transition: opacity 0.25s ease; }
.modal-fade-enter-from,
.modal-fade-leave-to { opacity: 0; }
</style>

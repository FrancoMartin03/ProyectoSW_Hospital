<!-- src/modules/summaries/ConfirmationModal.vue -->
<template>
  <Teleport to="body">
    <Transition name="modal-fade">
      <div v-if="isOpen" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-hospital-overlay backdrop-blur-md">
        <div class="modal-container bg-hospital-secondary border border-hospital-border rounded-3xl shadow-2xl w-full max-w-lg overflow-hidden text-hospital-text p-8 text-center space-y-6">
          
          <!-- Icono -->
          <div 
            class="w-20 h-20 mx-auto rounded-2xl flex items-center justify-center shadow-inner transition-transform duration-300 hover:scale-105" 
            :class="isError 
              ? 'bg-red-950/80 border border-red-800 text-red-400' 
              : 'bg-hospital-soft border border-hospital-border text-hospital-accent'"
          >
            <i class="bi text-3xl" :class="isError ? 'bi-exclamation-triangle-fill' : 'bi-check-circle-fill'"></i>
          </div>

          <!-- Título y Mensaje -->
          <div class="space-y-2">
            <h3 class="text-hospital-strong font-bold text-xl tracking-tight">{{ title }}</h3>
            <p class="text-sm text-hospital-subtle leading-relaxed max-w-sm mx-auto">{{ message }}</p>
          </div>

          <!-- Botón de Aceptación -->
          <div class="pt-3">
            <button 
              type="button" 
              class="w-full py-3 text-sm font-bold rounded-xl transition-all cursor-pointer shadow-lg active:scale-95"
              :class="isError 
                ? 'bg-red-600 text-white hover:bg-red-700 shadow-red-900/30' 
                : 'bg-hospital-accent text-hospital-on-accent hover:bg-hospital-accent-hover shadow-hospital-accent/20'"
              @click="$emit('close')"
            >
              Aceptar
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
  title: { type: String, default: '¡Operación Exitosa!' },
  message: { type: String, default: 'La solicitud se procesó correctamente.' },
  isError: { type: Boolean, default: false }
});

defineEmits(['close']);
</script>

<style scoped>
/* Animaciones mejoradas con efecto de escala y fundido suave */
.modal-fade-enter-active {
  transition: opacity 0.3s cubic-bezier(0.16, 1, 0.3, 1);
}
.modal-fade-leave-active {
  transition: opacity 0.2s cubic-bezier(0.7, 0, 0.84, 0);
}

.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}

.modal-fade-enter-active .modal-container {
  animation: modalIn 0.35s cubic-bezier(0.34, 1.56, 0.64, 1) forwards;
}

.modal-fade-leave-active .modal-container {
  animation: modalOut 0.2s cubic-bezier(0.4, 0, 0.2, 1) forwards;
}

@keyframes modalIn {
  from {
    opacity: 0;
    transform: scale(0.9) translateY(12px);
  }
  to {
    opacity: 1;
    transform: scale(1) translateY(0);
  }
}

@keyframes modalOut {
  from {
    opacity: 1;
    transform: scale(1) translateY(0);
  }
  to {
    opacity: 0;
    transform: scale(0.92) translateY(8px);
  }
}
</style>
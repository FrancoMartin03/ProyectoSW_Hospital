<!-- src/modules/sectors/ConfirmationModal.vue -->
<template>
  <Teleport to="body">
    <Transition name="modal-fade">
      <div v-if="isOpen" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-hospital-overlay backdrop-blur-md">
        <div class="modal-container bg-hospital-secondary border border-hospital-border rounded-3xl shadow-2xl w-full max-w-md overflow-hidden text-hospital-text p-6 text-center space-y-4 transform transition-all">
          
          <!-- Icono -->
          <div 
            class="w-16 h-16 mx-auto rounded-2xl flex items-center justify-center shadow-inner" 
            :class="isError 
              ? 'bg-red-950/80 light:bg-red-100 border border-red-800 light:border-red-300 text-red-400 light:text-red-600' 
              : 'bg-hospital-soft border border-hospital-border text-hospital-accent'"
          >
            <i class="bi text-2xl" :class="isError ? 'bi-exclamation-triangle-fill' : 'bi-check-circle-fill'"></i>
          </div>

          <!-- Título y Mensaje -->
          <div class="space-y-1">
            <h3 class="text-hospital-strong font-bold text-lg tracking-tight">{{ title }}</h3>
            <p class="text-xs text-hospital-subtle">{{ message }}</p>
          </div>

          <!-- Botón de Aceptación -->
          <div class="pt-2">
            <button 
              type="button" 
              class="w-full py-2.5 text-xs font-bold rounded-xl transition-all cursor-pointer shadow-lg active:scale-95"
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
  message: { type: String, default: 'Los cambios se guardaron correctamente en el sistema.' },
  isError: { type: Boolean, default: false }
});

defineEmits(['close']);
</script>

<style scoped>
.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.25s ease;
}
.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}
</style>
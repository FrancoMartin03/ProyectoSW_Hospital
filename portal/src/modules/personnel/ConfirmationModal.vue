<!-- src/modules/personnel/ConfirmationModal.vue -->
<template>
  <Teleport to="body">
    <Transition name="modal-fade">
      <div v-if="isOpen" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md">
        <div class="bg-[#0d3330] border border-[#164e4b] rounded-3xl shadow-2xl w-full max-w-md overflow-hidden text-[#e2e8f0] p-6 text-center space-y-4 transform transition-all">
          
          <!-- Icono  -->
          <div class="w-16 h-16 mx-auto rounded-2xl flex items-center justify-center shadow-inner" :class="isError ? 'bg-red-950/80 border border-red-800 text-red-400' : 'bg-[#134642] border border-[#164e4b] text-[#3bf4c7]'">
            <i class="bi text-2xl" :class="isError ? 'bi-exclamation-triangle-fill' : 'bi-check-circle-fill'"></i>
          </div>

          <!-- Título y Mensaje -->
          <div class="space-y-1">
            <h3 class="text-white font-bold text-lg tracking-tight">{{ title }}</h3>
            <p class="text-xs text-gray-300">{{ message }}</p>
          </div>

          <!-- Botón de Aceptación -->
          <div class="pt-2">
            <button 
              type="button" 
              class="w-full py-2.5 text-xs font-bold rounded-xl transition-all cursor-pointer shadow-lg active:scale-95"
              :class="isError ? 'bg-red-600 text-white hover:bg-red-700 shadow-red-900/30' : 'bg-[#3bf4c7] text-[#051614] hover:bg-[#22d3a7] shadow-[#3bf4c7]/20'"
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
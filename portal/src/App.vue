<!-- src/App.vue -->
<template>
  <!-- BANNER GLOBAL DE PÉRDIDA DE CONEXIÓN  -->
  <Transition name="slide-down">
    <div 
      v-if="conexionPerdida" 
      class="fixed top-0 inset-x-0 z-[9999] bg-hospital-secondary border-b border-hospital-border text-hospital-strong px-4 py-2.5 text-center font-semibold text-xs sm:text-sm flex items-center justify-center gap-2 shadow-2xl backdrop-blur-md"
    >
      <i class="bi bi-wifi-off text-hospital-accent text-base animate-pulse"></i>
      <span>Sin conexión con el servidor. Verificá tu red antes de guardar cambios.</span>
      <button 
        @click="verificarConexion" 
        class="ml-2 px-2.5 py-0.5 bg-hospital-soft text-hospital-accent hover:opacity-80 rounded text-xs cursor-pointer transition-opacity"
      >
        Reintentar
      </button>
    </div>
  </Transition>

  <!-- Renderiza dinámicamente las vistas según la ruta (/login, /requests, etc.) -->
  <router-view />
</template>

<script setup>
import { onMounted, onUnmounted } from 'vue';
import { useHealthCheck } from './composables/useHealthCheck';

const { conexionPerdida, verificarConexion, iniciarMonitoreo, detenerMonitoreo } = useHealthCheck();

onMounted(() => {
  iniciarMonitoreo(15000); // Chequea la conexión cada 15 segundos en toda la app
});

onUnmounted(() => {
  detenerMonitoreo();
});
</script>

<style scoped>
.slide-down-enter-active,
.slide-down-leave-active {
  transition: transform 0.25s ease, opacity 0.25s ease;
}
.slide-down-enter-from,
.slide-down-leave-to {
  transform: translateY(-100%);
  opacity: 0;
}
</style>
<!-- src/App.vue -->
<template>
  <!-- BANNER GLOBAL DE PÉRDIDA DE CONEXIÓN (Oculto en modo mantenimiento) -->
  <Transition name="slide-down">
    <div 
      v-if="conexionPerdida && route.path !== '/maintenance'" 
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

  <router-view />
</template>

<script setup>
import { onMounted, onUnmounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useHealthCheck } from './composables/useHealthCheck';
import api from './services/api';

const route = useRoute();
const router = useRouter();
const { conexionPerdida, verificarConexion, iniciarMonitoreo, detenerMonitoreo } = useHealthCheck();

let maintenanceCheckInterval = null;

onMounted(() => {
  iniciarMonitoreo(15000);

  maintenanceCheckInterval = setInterval(async () => {
    if (route.path === '/maintenance') return;

    try {
      await api.get('/health');
    } catch (error) {
      if (error.response && error.response.status === 503) {
        const message = error.response.data?.error || 'El sistema se encuentra en mantenimiento programado.';
        sessionStorage.setItem('maintenance_message', message);
        detenerMonitoreo();
        router.push({ path: '/maintenance', query: { message } });
      }
    }
  }, 10000);
});

onUnmounted(() => {
  detenerMonitoreo();
  if (maintenanceCheckInterval) {
    clearInterval(maintenanceCheckInterval);
  }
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
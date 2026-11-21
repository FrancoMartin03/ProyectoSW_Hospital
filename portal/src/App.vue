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
const PREVIOUS_ROUTE_KEY = 'pre_maintenance_route';

const activarMantenimiento = (message) => {
  const msg = message || 'El sistema se encuentra en mantenimiento programado.';
  sessionStorage.setItem('maintenance_message', msg);

  if (route.path !== '/maintenance' && !sessionStorage.getItem(PREVIOUS_ROUTE_KEY)) {
    sessionStorage.setItem(PREVIOUS_ROUTE_KEY, route.fullPath || '/');
  }

  detenerMonitoreo();
  if (route.path !== '/maintenance') {
    router.replace({ path: '/maintenance', query: { message: msg } });
  }
};

const desactivarMantenimiento = async () => {
  sessionStorage.removeItem('maintenance_message');
  const destino = sessionStorage.getItem(PREVIOUS_ROUTE_KEY) || '/';
  sessionStorage.removeItem(PREVIOUS_ROUTE_KEY);

  iniciarMonitoreo(15000);
  await verificarConexion();

  if (route.path === '/maintenance') {
    router.replace(destino);
  }
};

const consultarEstadoMantenimiento = async () => {
  try {
    const { data } = await api.get('/configuration');
    if (data?.maintenance_mode) {
      activarMantenimiento(data.maintenance_message);
    } else if (route.path === '/maintenance') {
      await desactivarMantenimiento();
    }
  } catch (error) {
    if (error.response?.status === 503) {
      activarMantenimiento(error.response.data?.error);
    }
    // Si no hay respuesta (error.request), lo maneja useHealthCheck como pérdida de conexión
  }
};

onMounted(() => {
  iniciarMonitoreo(15000);
  consultarEstadoMantenimiento();

  maintenanceCheckInterval = setInterval(consultarEstadoMantenimiento, 4000);
});

onUnmounted(() => {
  detenerMonitoreo();
  if (maintenanceCheckInterval) {
    clearInterval(maintenanceCheckInterval);
  }
});
</script>
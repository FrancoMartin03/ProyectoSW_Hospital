<template>
  <div class="fixed inset-0 w-full min-h-screen bg-[#051614] text-[#e2e8f0] flex items-center justify-center p-4 sm:p-6 box-border font-sans overflow-y-auto z-[10000]">
    <main class="w-full max-w-4xl bg-[#0d3330] border border-[#164e4b] rounded-2xl p-6 sm:p-8 md:p-10 shadow-[0_20px_40px_rgba(0,0,0,0.7)] box-border relative overflow-hidden transition-all duration-300 my-auto">
      
      <div class="absolute -top-24 -right-24 w-48 h-48 bg-[#3bf4c7]/10 rounded-full blur-3xl pointer-events-none"></div>

      <!-- Estructura optimizada en Grid -->
      <div class="grid grid-cols-1 md:grid-cols-12 gap-6 md:gap-8 items-center">
        
        <!-- Columna Izquierda: Icono y Títulos -->
        <div class="md:col-span-5 text-center md:text-left flex flex-col items-center md:items-start pb-4 md:pb-0 md:pr-6">
          <div class="relative inline-flex items-center justify-center w-16 h-16 sm:w-20 sm:h-20 bg-[#3bf4c7]/10 text-[#3bf4c7] rounded-full mb-4 shadow-inner group shrink-0">
            <i class="bi bi-tools text-2xl sm:text-3xl transition-transform duration-500 group-hover:rotate-45"></i>
            <span class="absolute inset-0 rounded-full border border-[#3bf4c7]/30 animate-ping opacity-25"></span>
          </div>
          <h1 class="font-bold text-white text-2xl sm:text-3xl mb-2 leading-tight tracking-tight">
            Mantenimiento Programado
          </h1>
          <p class="text-[#3bf4c7] text-xs uppercase tracking-widest font-semibold m-0 opacity-90">
            Gestión Hospital - Servicio de Alimentación
          </p>
        </div>

        <!-- Columna Derecha: Mensaje, Alerta y Botones  -->
        <div class="md:col-span-7 flex flex-col justify-between space-y-4">
          
          <!-- Mensaje dinámico de mantenimiento -->
          <div class="bg-[#061c1a] border border-[#164e4b]/60 rounded-xl p-4 sm:p-5 shadow-inner">
            <p class="text-[#e2e8f0] text-sm sm:text-base leading-relaxed m-0 opacity-90">
              {{ maintenanceMessage }}
            </p>
          </div>

          <!-- Alerta de reintento -->
          <transition name="fade">
            <div v-if="feedbackMessage" class="p-3 rounded-lg bg-[#3b0d0d] text-[#ffb3b3] border-l-4 border-[#dc3545] text-xs sm:text-sm flex items-center gap-2">
              <i class="bi bi-exclamation-circle-fill shrink-0"></i>
              <span>{{ feedbackMessage }}</span>
            </div>
          </transition>

          <!-- Panel de Acciones  -->
          <div class="space-y-3 pt-1">
            <button 
              @click="checkSystemStatus"
              :disabled="isChecking"
              class="w-full bg-[#3bf4c7] border border-[#3bf4c7] text-[#051614] font-semibold py-3.5 px-6 rounded-xl text-sm sm:text-base cursor-pointer transition-all hover:bg-[#22d3a7] active:scale-[0.99] disabled:opacity-50 flex items-center justify-center gap-2 shadow-lg shadow-[#3bf4c7]/10"
            >
              <i :class="isChecking ? 'bi bi-arrow-repeat animate-spin' : 'bi bi-arrow-clockwise'" class="text-lg"></i>
              <span>{{ isChecking ? 'Verificando sistema...' : 'Comprobar estado del servidor' }}</span>
            </button>
          </div>

        </div>
      </div>

      <!-- Pie de página informativo  -->
      <footer class="mt-6 sm:mt-8 pt-4 border-t border-[#164e4b]/50 text-center">
        <p class="text-[11px] sm:text-xs text-[#64748b] m-0 flex items-center justify-center gap-1.5">
          <i class="bi bi-info-circle text-[#3bf4c7]"></i> 
          El sistema se reanudará automáticamente al finalizar las tareas.
        </p>
      </footer>

    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import api from '../../services/api';

const route = useRoute();
const router = useRouter();
const isChecking = ref(false);
const feedbackMessage = ref('');

const maintenanceMessage = ref(
  route.query.message ||
  sessionStorage.getItem('maintenance_message') ||
  'El sistema se encuentra en mantenimiento programado. Por favor, intente más tarde.'
);

const fetchLatestMaintenanceMessage = async () => {
  try {
    const response = await api.get('/health');
    if (response.status === 200) {
      sessionStorage.removeItem('maintenance_message');
      router.push('/');
    }
  } catch (error) {
    if (error.response?.status === 503 && error.response.data?.error) {
      maintenanceMessage.value = error.response.data.error;
      sessionStorage.setItem('maintenance_message', error.response.data.error);
    }
  }
};

onMounted(() => {
  fetchLatestMaintenanceMessage();
});

const checkSystemStatus = async () => {
  isChecking.value = true;
  feedbackMessage.value = '';

  try {
    const response = await api.get('/health');
    if (response.status === 200) {
      sessionStorage.removeItem('maintenance_message');
      window.location.href = '/';
    }
  } catch (error) {
    const status = error.response?.status;
    if (status === 503) {
      feedbackMessage.value = 'El servidor continúa en tareas de mantenimiento.';
      if (error.response.data?.error) {
        maintenanceMessage.value = error.response.data.error;
        sessionStorage.setItem('maintenance_message', error.response.data.error);
      }
    } else {
      feedbackMessage.value = 'No se pudo establecer conexión con el servidor. Reintente en unos minutos.';
    }
  } finally {
    isChecking.value = false;
  }
};
</script>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
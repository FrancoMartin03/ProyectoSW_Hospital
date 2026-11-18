// src/composables/useHealthCheck.js
import { ref } from 'vue';
import api from '../services/api'; 

const conexionPerdida = ref(false);
let intervalId = null;

export function useHealthCheck() {
  const verificarConexion = async () => {
    // Validación rápida nativa del navegador
    if (!navigator.onLine) {
      conexionPerdida.value = true;
      return;
    }

    try {
      await api.get('/health', { timeout: 4000 });
      conexionPerdida.value = false;
    } catch (error) {
      // Si la API responde con 503 (Modo Mantenimiento activo)
      if (error.response && error.response.status === 503) {
        // Nos aseguramos de NO marcar pérdida de red. 
        // El interceptor de api.js se encargará de la redirección.
        conexionPerdida.value = false;
        return;
      }

      // Si el servidor no responde (problema de red real / backend caído)
      if (!error.response) {
        conexionPerdida.value = true;
      } else {
        // Para cualquier otro código de error HTTP del servidor
        conexionPerdida.value = false;
      }
    }
  };

  const iniciarMonitoreo = (ms = 15000) => {
    if (intervalId) return;

    verificarConexion();
    intervalId = setInterval(verificarConexion, ms);

    window.addEventListener('offline', () => { conexionPerdida.value = true; });
    window.addEventListener('online', verificarConexion);
  };

  const detenerMonitoreo = () => {
    if (intervalId) {
      clearInterval(intervalId);
      intervalId = null;
    }
    window.removeEventListener('offline', () => { conexionPerdida.value = true; });
    window.removeEventListener('online', verificarConexion);
  };

  return {
    conexionPerdida,
    verificarConexion,
    iniciarMonitoreo,
    detenerMonitoreo
  };
}
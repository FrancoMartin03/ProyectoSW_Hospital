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
      // Como '/api/health' es público y no requiere token, se ejecuta directo
      await api.get('/health', { timeout: 4000 });
      conexionPerdida.value = false;
    } catch (error) {
      // Si el servidor no responde (problema de red / backend caído)
      if (!error.response) {
        conexionPerdida.value = true;
      } else if (error.response.status === 503) {
        // Si la API responde con 503 (Mantenimiento), el interceptor ya redirige, 
        // pero evitamos marcar error de red genérico.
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
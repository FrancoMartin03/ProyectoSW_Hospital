import { defineStore } from 'pinia';
import { generalSettingsService } from '../services/generalSettingsService';

// Los mismos valores por defecto que el backend; quedan si /api/configuration falla o tarda.
const DEFAULTS = {
  perPage: 10,
  horarioCorte: '18:00',
  horariosComidas: {
    desayuno: { desde: '05:00', hasta: '11:00' },
    almuerzo: { desde: '11:00', hasta: '15:00' },
    merienda: { desde: '15:00', hasta: '19:00' },
    cena: { desde: '19:00', hasta: '05:00' }, // cruza la medianoche
  },
};

// Parámetros generales del sistema, leídos una vez al iniciar la app (main.js).
export const useConfigStore = defineStore('config', {
  state: () => structuredClone(DEFAULTS),
  actions: {
    // Nunca lanza: si la API falla (incluido el 503 de mantenimiento) o tarda, siguen los defaults
    async cargar() {
      try {
        const data = await generalSettingsService.getConfiguration();
        this.perPage = data.per_page ?? DEFAULTS.perPage;
        this.horarioCorte = data.horario_corte ?? DEFAULTS.horarioCorte;
        this.horariosComidas = data.horarios_comidas ?? structuredClone(DEFAULTS.horariosComidas);
      } catch (error) {
        console.warn('No se pudo leer la configuración; se usan los valores por defecto.', error);
      }
    },
  },
});

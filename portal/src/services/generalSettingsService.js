import api from './api';

// Catálogos de Configuración general, para llenar los combos. Cada ítem es { id, nombre }.
export const generalSettingsService = {

    async getConfiguration() {
        const { data } = await api.get('/configuration');
        return data;
    },

    async getMenuTypes() {
        const { data } = await api.get('/menu-types');
        return data.menu_types; // [{ id, nombre }]
    },

    async getPersonnelTypes() {
        const { data } = await api.get('/personnel-types');
        return data.personnel_types; // [{ id, nombre }]
    },

    // Parámetros públicos (sin token). Timeout corto para no demorar el arranque de la app.
    async getConfiguration() {
        const { data } = await api.get('/configuration', { timeout: 3000 });
        return data; // { per_page, horarios_comidas, horario_corte, maintenance_mode, maintenance_message }
    }

}

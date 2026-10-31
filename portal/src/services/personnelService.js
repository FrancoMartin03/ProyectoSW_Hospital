import api from './api';

export const personnelService = {
  // Obtener listado con filtros y paginación
  async getPersonnel(params = {}) {
    const response = await api.get('/personnel', { params });
    return response.data; // Devuelve { total, pages, current_page, personnel }
  },

  // Crear personal
  async create(data) {
    const response = await api.post('/personnel', data);
    return response.data;
  },

  // Actualizar personal
  async update(dni, data) {
    const response = await api.put(`/personnel/${dni}`, data);
    return response.data;
  },

  // Eliminar o dar de baja lógicamente
  async remove(dni) {
    const response = await api.delete(`/personnel/${dni}`);
    return response.data;
  },

  // Importación masiva de personal desde CSV
  async previewCsv(file) {
    const formData = new FormData();
    formData.append('archivo_csv', file);
    const response = await api.post('/personnel/import-preview', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    });
    return response.data; // Devuelve { nuevos, existentes, errores }
  },

  // Confirmar la importación masiva 
  async confirmImport(registrosSeleccionados) {
    const response = await api.post('/personnel/import-confirm', {
      registros_seleccionados: registrosSeleccionados
    });
    return response.data;
  }
};
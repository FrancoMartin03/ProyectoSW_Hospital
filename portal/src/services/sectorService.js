// src/services/sectorService.js
import api from './api';

export const sectorService = {
  // Obtener listado de sectores con filtros (nombre, estado, jefe_id) y paginación
  async getSectors(params = {}) {
    const response = await api.get('/sectors', { params });
    return response.data;
  },

  // Obtener detalle de un sector y sus jefes candidatos/seleccionados
  async getSector(id) {
    const response = await api.get(`/sectors/${id}`);
    return response.data;
  },

  // Obtener el personal asignado a un sector específico
  async getSectorPersonnel(id, params = {}) {
    const response = await api.get(`/sectors/${id}/personnel`, { params });
    return response.data;
  },

  // Crear un nuevo sector
  async create(data) {
    const payload = {
      nombre: data.nombre,
      descripcion: data.descripcion || '',
      es_residentes: Boolean(data.es_residentes), // ✅ AGREGADO AQUÍ
      jefes_ids: Array.isArray(data.jefes_ids) ? data.jefes_ids.map(Number) : []
    };
    const response = await api.post('/sectors', payload);
    return response.data;
  },

  // Actualizar un sector existente
  async update(id, data) {
    const payload = {
      nombre: data.nombre,
      descripcion: data.descripcion || '',
      es_residentes: Boolean(data.es_residentes), // ✅ AGREGADO AQUÍ
      jefes_ids: Array.isArray(data.jefes_ids) ? data.jefes_ids.map(Number) : []
    };
    const response = await api.put(`/sectors/${id}`, payload);
    return response.data;
  },

  // Dar de baja o eliminar un sector
  async remove(id) {
    const response = await api.delete(`/sectors/${id}`);
    return response.data;
  }
};
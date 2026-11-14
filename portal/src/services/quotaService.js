import api from './api';

export const quotaService = {
  // Consulta los cupos con filtros y paginación.
    async getQuotas(params = {}) {
    const response = await api.get('/quotas/', { params });
    return response.data;
  },

    // Consulta por un cupo 
    async getQuota(id) {
      const response = await api.get(`/quotas/${id}`);
      return response.data;
    },

    // Crea un cupo con los datos del formulario
    async createQuota(data) {
        const payload = {
            sector_id: Number(data.sector_id),
            tipo_comida: data.tipo_comida,
            cantidad: Number(data.cantidad),
        };
        const response = await api.post('/quotas/', payload);
        return response.data;
    },

    //Actualiza un cupo con los datos del formulario
    async updateQuota(id, data) {
        const payload = {
            sector_id: Number(data.sector_id),
            tipo_comida: data.tipo_comida,
            cantidad: Number(data.cantidad),
        };
        const response = await api.put(`/quotas/${id}`, payload);
        return response.data;
    },

    // Elimina un cupo
    async deleteQuota(id) {
        await api.delete(`/quotas/${id}`);
    },
};


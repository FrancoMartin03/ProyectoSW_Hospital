import api from './api';

export const requestService = {
    // Consulta los pedidos con filtros y paginación.
    async getRequests(params = {}) {
        const response = await api.get('/requests/', { params });
        return response.data;
    },
    // Consulta por un pedido
    async getRequest(id) {
        const response = await api.get(`/requests/${id}`);
        return response.data;
    },
    // Consulta todos los pedidos existentes dentro de un rango.
    async getRequestsInRange(from, to) {
        const items = []
        let page = 1
        let pages = 1

        do {
            const response = await api.get('/requests/', {
                params: {
                    fechainicio: from,
                    fechafin: to,
                    page,
                    per_page: 25
                }
            })

            const data = response.data
            items.push(...(data.items || []))
            pages = data.pages || 1
            page += 1
        } while (page <= pages)

        return items
    },
    // Crea un pedido con los datos del formulario
    async createRequest(data) {
        const payload = {
            periodicidad: data.periodicidad,
            desde: data.desde,
            hasta: data.hasta || null,
            excluir_fechas: data.excluir_fechas || [],
            detalle: data.detalle
            }
            if (data.sector_id) {
                payload.sector_id = Number(data.sector_id);
            }
        const response = await api.post('/requests/', payload);
        return response.data;
    },
    //Actualiza un pedido con los datos del formulario
    async updateRequest(id, data) {
        const payload = {
            detalle: data.detalle
        }
        const response = await api.put(`/requests/${id}`, payload)
        return response.data
    },
    // Elimina un pedido
    async deleteRequest(id) {
        await api.delete(`/requests/${id}`);
    },
    // Obtiene las condiciones calculadas por la API sin guardar el pedido.
    async previewRequest(data, requestId = null) {
        const payload = {
            periodicidad: data.periodicidad,
            desde: data.desde,
            hasta: data.hasta || null,
            excluir_fechas: data.excluir_fechas || [],
            detalle: data.detalle

        }

        if (data.sector_id) {
            payload.sector_id = Number(data.sector_id)
        }

        const ruta = requestId
            ? `/requests/${requestId}/preview`
            : '/requests/preview'
        const response = await api.post(ruta, payload)
        return response.data
    }
};

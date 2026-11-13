import api from './api';

export const deliveryService = {
    //Obtener listado con filtros y paginación
    async getDeliveries(params = {}){
        const response = await api.get('/delivery/list', { params });
        return response.data;
    },

    //Agregar solicitud autorizada al listado para entregar
    async addDeliveryToRegistration(data){
        const response = await api.post('/delivery/registration/add', data);
        return response.data;
    },

    //Registrar entrega
    async registerDeliveries(data){
        const response = await api.post('/delivery', data);
        return response.data;
    },

    //Obtener detalle de una comida entregada
    async getDelivery(id){
        const response = await api.get(`/delivery/detail/${id}`);
        return response.data;
    },

    //Obtener el resumen de entregas, diferenciando comidas entregadas y no entregadas(autorizadas)
    async summary(params = {}){
        const response = await api.get('/delivery/summary/data', { params });
        return response.data;
    }
};
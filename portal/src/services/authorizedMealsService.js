import api from './api';

export const authorizedMealsService = {
    //Obtener las comidas autorizadas de una persona para una fecha
    async getByPerson(dni, params = {}){
        const response = await api.get(`/auth-meals/${encodeURIComponent(dni)}`, { params });
        return response.data;
    },

    //Buscar comidas autorizadas por nombre u otros filtros
    async getAuthorizedMeals(params = {}){
        const response = await api.get('/auth-meals/', { params });
        return response.data;
    }
};

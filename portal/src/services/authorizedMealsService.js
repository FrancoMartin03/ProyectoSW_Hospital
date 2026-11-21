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
    },

    async downloadAuthorizedMealsCsv(params = {}, filename = 'comidas_autorizadas.csv') {
        try {
            const response = await api.get('/auth-meals/', {
                params: { ...params, formato: 'csv' },
                responseType: 'blob'
            });
            const blob = new Blob([response.data], { type: 'text/csv;charset=utf-8;' });
            const url = window.URL.createObjectURL(blob);
            const link = document.createElement('a');
            link.href = url;
            link.download = filename;
            document.body.appendChild(link);
            link.click();
            link.remove();
            window.URL.revokeObjectURL(url);
        } catch (error) {
            let message = error.response?.data?.error || error.message || 'No se pudo exportar el archivo CSV.';
            if (error.response?.data instanceof Blob) {
                const responseText = await error.response.data.text();
                try {
                    const responseData = JSON.parse(responseText);
                    message = responseData.error || responseData.message || message;
                } catch (parseError) {
                    if (!(parseError instanceof SyntaxError)) throw parseError;
                }
            }
            throw new Error(message);
        }
    }
};

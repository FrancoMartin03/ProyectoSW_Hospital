import api from './api';
    

// saca los filtros vacios para no mandar parametros vacios a la API
    function limpiar(params) {
        return Object.fromEntries(
            Object.entries(params).filter(([, v]) => v !== '' && v !== null && v !== undefined)
        );    
    }


export const authorizationService = {

    //obtener listado con filtros y pagiancion
    async getAuthorizations(params = {}) { 
        const response = await api.get('/authorizations', { params: limpiar(params) }); //Usamos const en vez de let para que la variable no pueda ser reasignada accidentalmente
        return response.data;
    }, 

    async getAuthorizationDetail(id){
        const response = await api.get(`/authorizations/${id}`);
        return response.data;
    },


    //payload: { ultima_modificacion, decisiones: [{ solicitud_id, autorizada }], motivo?}
    async authorizeRequest(id, payload) {
        const { data } = await api.put(`/authorizations/${id}`, payload)
        return data //el detalle actualizado
    },

    //payload: { motivo, ultima_modificacion }
    async rejectRequest(id, payload) {
        const { data } = await api.post(`/authorizations/${id}/reject`, payload)
        return data;
    },

    async dates(filtros){
        const { data } = await api.get('/authorization-dates', { params: limpiar(filtros) });
        return data // { fechas: [..], fecha_anterior_con_datos, fecha_siguiente_con_datos }
    },


    //payload: {fecha_desde, fecha_hasta?, excluir: [dni,...]}
    async generateResidentLunches(payload){
        const { data } = await api.post('/resident-lunches', payload);
        return data;
    },

    // Tipos de menú y de personal para los filtros: { tipos_personal, tipos_menu, sectores },
    // cada uno [{ id, nombre }]. Es el endpoint de Personal; personnelService no lo expone.
    async getPersonnelMetadata() {
        const { data } = await api.get('/personnel/metadata');
        return data;
    },

    // CSV "Totales por sector": usa el resumen de Cristian, que llama distinto a dos filtros:
    // "sector" en vez de sector_id, y tipo_menu por id (mi filtro guarda el nombre).
    // tiposMenu: [{ id, nombre }] de /personnel/metadata; si no está cargada, tipo_menu no se manda.
    // "estado" no se manda: el resumen filtra por estado de SOLICITUD (Pendiente, Autorizada...)
    // y el mío es de PEDIDO (Confirmado, Autorizado...); mandarlo daría 400.
    async downloadTotalesCsv(filtros, tiposMenu, nombreArchivo) {
        // eslint-disable-next-line no-unused-vars
        const { sector_id, tipo_menu, estado, ...resto } = filtros;
        const menu = tipo_menu ? tiposMenu?.find((m) => m.nombre === tipo_menu) : null;
        const params = { ...resto, sector: sector_id, tipo_menu: menu?.id };
        return authorizationService.downloadCsv('/summaries/authorization', params, nombreArchivo);
    },

    // url: endpoint de otro módulo que acepte formato=csv (ej. '/summaries/authorization')
    async downloadCsv(url, filtros, nombreArchivo) {
        try {
            const { data } = await api.get(url, {
                params: { ...limpiar(filtros), formato: 'csv' },
                responseType: 'blob' // binario: no lo parseamos como JSON
            });
            const href = URL.createObjectURL(data);
            const a = document.createElement('a');
            a.href = href;
            a.download = nombreArchivo;
            document.body.appendChild(a); // algunos navegadores solo descargan si el link está en la página
            a.click();                    // dispara la descarga
            a.remove();
            URL.revokeObjectURL(href);    // liberamos el objeto URL para evitar fugas de memoria
        } catch (error) {
            // Con responseType 'blob', el JSON del error también llega como Blob.
            // Lo convertimos de vuelta a objeto, para que leerError lo lea como siempre.
            const body = error.response?.data;
            if (body instanceof Blob) {
                try {
                    error.response.data = JSON.parse(await body.text());
                } catch {
                    error.response.data = {}; // no era JSON: leerError usa el mensaje por defecto
                }
            }
            throw error; // el error original, con su status intacto
        }
    }

}
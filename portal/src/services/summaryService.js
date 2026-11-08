// src/services/summaryService.js
import api from './api';

const summaryEndpoints = {
  requests: 'request',
  authorizations: 'authorization',
  deliveries: 'delivery'
};

const getSummaryEndpoint = (type) => {
  const endpoint = summaryEndpoints[type];
  if (!endpoint) {
    throw new Error(`Tipo de resumen no válido: ${type}`);
  }
  return `/summaries/${endpoint}`;
};

export const summaryService = {
  // Obtener metadatos para poblar los filtros dinámicos (sectores y tipos de menú)
  async getMetadata() {
    const response = await api.get('/summaries/metadata');
    return response.data;
  },

  // Obtener reporte de solicitudes, autorizaciones o entregas según el tipo
  async getSummary(type, params = {}) {
    // type puede ser 'requests', 'authorizations' o 'deliveries'
    const cleanParams = {};

    if (params.agrupamiento) cleanParams.agrupamiento = params.agrupamiento;
    if (params.fecha_desde) cleanParams.fecha_desde = params.fecha_desde;
    if (params.fecha_hasta) cleanParams.fecha_hasta = params.fecha_hasta;
    if (params.sector !== '' && params.sector !== null && params.sector !== undefined) cleanParams.sector = Number(params.sector);
    if (params.tipo_comida) cleanParams.tipo_comida = params.tipo_comida;
    if (params.estado) cleanParams.estado = params.estado;
    if (params.tipo_menu !== '' && params.tipo_menu !== null && params.tipo_menu !== undefined) cleanParams.tipo_menu = Number(params.tipo_menu);
    if (params.condicion) cleanParams.condicion = params.condicion;
    if (params.page) cleanParams.page = Number(params.page);
    if (params.per_page) cleanParams.per_page = Number(params.per_page);

    const response = await api.get(getSummaryEndpoint(type), { params: cleanParams });
    return response.data;
  },

  // Exportar y forzar la descarga del reporte en archivo CSV
  async downloadCsv(type, params = {}) {
    const cleanParams = { ...params, formato: 'csv' };

    if (cleanParams.sector !== '' && cleanParams.sector !== null && cleanParams.sector !== undefined) {
      cleanParams.sector = Number(cleanParams.sector);
    }
    if (cleanParams.tipo_menu !== '' && cleanParams.tipo_menu !== null && cleanParams.tipo_menu !== undefined) {
      cleanParams.tipo_menu = Number(cleanParams.tipo_menu);
    }

    const response = await api.get(getSummaryEndpoint(type), {
      params: cleanParams,
      responseType: 'blob' // Clave para manejar la descarga binaria generada por responder_csv
    });

    // Generar el enlace dinámico para la descarga en el navegador
    const blob = new Blob([response.data], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `resumen_${type}.csv`);
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.URL.revokeObjectURL(url);

    return true;
  }
};
// src/services/summaryService.js
import api from './api';

const summaryEndpoints = {
  comparison: 'comparison',
  requests: 'requests',
  authorizations: 'authorizations',
  deliveries: 'deliveries'
};

const getSummaryEndpoint = (type) => {
  const endpoint = summaryEndpoints[type];
  if (!endpoint) {
    throw new Error(`Tipo de resumen no válido: ${type}`);
  }
  return `/summaries/${endpoint}`;
};

// Función auxiliar interna para limpiar y formatear los parámetros comunes
const cleanSummaryParams = (params = {}, extra = {}) => {
  const cleanParams = { ...extra };

  if (params.agrupamiento) cleanParams.agrupamiento = params.agrupamiento;
  if (params.fecha_desde) cleanParams.fecha_desde = params.fecha_desde;
  if (params.fecha_hasta) cleanParams.fecha_hasta = params.fecha_hasta;
  if (params.sector !== '' && params.sector !== null && params.sector !== undefined) {
    cleanParams.sector = Number(params.sector);
  }
  if (params.tipo_comida) cleanParams.tipo_comida = params.tipo_comida;
  if (params.estado) cleanParams.estado = params.estado;
  if (params.tipo_menu !== '' && params.tipo_menu !== null && params.tipo_menu !== undefined) {
    cleanParams.tipo_menu = Number(params.tipo_menu);
  }
  if (params.condicion) cleanParams.condicion = params.condicion;
  
  return cleanParams;
};

export const summaryService = {
  // Obtener metadatos para poblar los filtros dinámicos (sectores y tipos de menú)
  async getMetadata() {
    const response = await api.get('/summaries/metadata');
    return response.data;
  },

  // Obtener reporte de comparativa, solicitudes, autorizaciones o entregas según el tipo
  async getSummary(type, params = {}) {
    const cleanParams = cleanSummaryParams(params);
    if (params.page) cleanParams.page = Number(params.page);
    if (params.per_page) cleanParams.per_page = Number(params.per_page);

    const response = await api.get(getSummaryEndpoint(type), { params: cleanParams });
    return response.data;
  },

  // Exportar y forzar la descarga del reporte en CSV, XLSX o PDF
  async downloadReport(type, format = 'csv', params = {}) {
    const cleanParams = cleanSummaryParams(params, { formato: format });

    const mimeTypes = {
      csv: 'text/csv;charset=utf-8;',
      xlsx: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
      pdf: 'application/pdf'
    };

    try {
      const response = await api.get(getSummaryEndpoint(type), {
        params: cleanParams,
        responseType: 'blob'
      });

      const filename = type === 'comparison'
        ? `comparativa_general.${format}`
        : `resumen_${type}.${format}`;

      const blob = new Blob([response.data], { type: mimeTypes[format] || 'application/octet-stream' });
      const url = window.URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', filename);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);

      return true;
    } catch (error) {
      if (error.response?.data instanceof Blob) {
        try {
          const textData = await error.response.data.text();
          const errJson = JSON.parse(textData);
          const mensajeBackend = errJson.error || errJson.message;
          if (mensajeBackend) throw new Error(mensajeBackend);
        } catch (e) {
          if (e.message && !e.message.includes('JSON')) throw e;
        }
      }
      throw new Error(error.response?.data?.error || error.message || `Error al exportar el archivo ${format.toUpperCase()}.`);
    }
  }
};
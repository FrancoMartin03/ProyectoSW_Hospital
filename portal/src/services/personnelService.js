import api from './api';

export const personnelService = {
  // Obtener listado con filtros y paginación
  async getPersonnel(params = {}) {
    const response = await api.get('/personnel', { params });
    return response.data; 
  },

  // Crear personal 
  async create(data) {
    const payload = {
      dni: data.dni,
      nombreCompleto: data.nombreCompleto || data.nombre_completo,
      tipo_id: data.tipo_id ? Number(data.tipo_id) : null,
      tipoMenu_id: data.tipoMenu_id ? Number(data.tipoMenu_id) : (data.tipo_menu_id ? Number(data.tipo_menu_id) : null),
      sector_id: data.sector_id !== '' && data.sector_id !== null && data.sector_id !== undefined ? Number(data.sector_id) : null
    };
    const response = await api.post('/personnel/crear-personal', payload);
    return response.data;
  },

  // Actualizar personal
  async update(dni, data) {
    const payload = {
      nombreCompleto: data.nombreCompleto || data.nombre_completo,
      tipo_id: data.tipo_id ? Number(data.tipo_id) : null,
      tipoMenu_id: data.tipoMenu_id ? Number(data.tipoMenu_id) : (data.tipo_menu_id ? Number(data.tipo_menu_id) : null),
      activo: data.activo !== undefined ? data.activo : true
    };

    // Solo enviamos sector_id si viene definido y es un número válido
    if (data.sector_id !== undefined && data.sector_id !== null && data.sector_id !== '') {
      payload.sector_id = Number(data.sector_id);
    }

    const response = await api.put(`/personnel/${dni}`, payload);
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
    return response.data;
  },

  // Confirmar la importación masiva
  async confirmImport(registrosSeleccionados) {
    const registrosMapeados = registrosSeleccionados.map(item => ({
      dni: item.dni,
      nombreCompleto: item.nombreCompleto || item.nombre_completo,
      tipo_id: Number(item.tipo_id),
      tipoMenu_id: Number(item.tipoMenu_id || item.tipo_menu_id),
      sector_id: item.sector_id !== null && item.sector_id !== undefined && item.sector_id !== '' ? Number(item.sector_id) : null
    }));

    const response = await api.post('/personnel/import-confirm', {
      registros_seleccionados: registrosMapeados
    });
    return response.data;
  },

  async getAllPersonnel(params = {}) {
    const personnel = [];
    let page = 1;
    let pages = 1;

    do {
      const data = await this.getPersonnel({
        ...params,
        activo: true,
        sort_by: 'dni',
        page,
        per_page: 25
      });

      personnel.push(...(data.personnel || []));
      pages = data.pages || 1;
      page += 1;
    } while (page <= pages);

    return personnel;
  },

  async getMetadata() {
    const response = await api.get('/personnel/metadata');
    return response.data;
  }
};

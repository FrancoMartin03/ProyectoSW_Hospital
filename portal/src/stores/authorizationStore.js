import {defineStore} from 'pinia';
import {hoyIso} from '../utils/fechas.js';
import {useConfigStore} from './configStore.js';


//guardamos los filtros y la fecha seleccionada para que no se pierdan al navegar entre vistas
// ej, entra a un pedido y vuelve, los filtros van a seguir ahi.
export const useAuthorizationStore = defineStore('authorization', {
  state: () => ({
    modo: 'dia', 
    fecha: hoyIso(),
    filtros: {
      sector_id: '', tipo_comida: '', estado: '', tipo_menu: '', condicion: ''
    },
    page: 1,
    perPage: useConfigStore().perPage || 10, // registros por página de /api/configuration
  }),
})
<!-- src/modules/sectors/SectorsView.vue -->
<template>
  <div class="p-4 md:p-6 space-y-6 text-[#e2e8f0] animate-fadeIn">
    <div class="space-y-6">
      
      <!-- ENCABEZADO -->
      <header class="bg-[#0d3330] border border-[#164e4b] rounded-2xl shadow-xl p-5 flex flex-col sm:flex-row justify-between items-sm-center gap-4 transition-all duration-300 hover:border-[#3bf4c7]/30">
        <div>
          <h5 class="text-xl font-bold text-white mb-1 tracking-tight">Listado de Sectores</h5>
          <p class="text-[#cbd5e1] text-sm m-0">Administración de sectores de entrega y sus jefes asignados.</p>
        </div>
        <div class="flex items-center gap-2">
          <!-- Botón Nuevo Sector -->
          <button 
            v-if="authStore.hasPermission('sector_new')" 
            type="button" 
            class="px-4 py-2 text-xs md:text-sm font-semibold text-[#051614] bg-[#3bf4c7] rounded-xl hover:bg-[#22d3a7] transition-all duration-200 flex items-center gap-2 cursor-pointer shadow-md hover:shadow-[#3bf4c7]/20 active:scale-95" 
            @click="openCreateModal"
          >
            <i class="bi bi-plus-lg font-bold"></i> Nuevo Sector
          </button>
        </div>
      </header>

      <!-- PANEL DE FILTROS Y BÚSQUEDA -->
      <SectorFilters 
        v-model:filters="filters" 
        :metadata="metadata" 
        @filter="loadData" 
        @reset="resetFilters" 
        @debounced-fetch="debouncedFetch"
      />

      <section class="bg-[#0d3330] border border-[#164e4b] rounded-2xl shadow-xl overflow-hidden">
        
        <!-- VISTA DE TABLA (escritorio) -->
        <div class="hidden md:block overflow-x-auto">
          <table class="w-full text-left border-collapse">
            <thead>
              <tr class="bg-[#051614]/80 text-xs uppercase tracking-wider text-[#3bf4c7] border-b border-[#164e4b]">
                <th class="py-3.5 px-4 pl-6 font-bold">ID</th>
                <th class="py-3.5 px-4 font-bold">Nombre del Sector</th>
                <th class="py-3.5 px-4 font-bold">Descripción</th>
                <th class="py-3.5 px-4 font-bold">Jefes de Servicio</th>
                <th class="py-3.5 px-4 font-bold">Estado</th>
                <th class="py-3.5 px-4 pr-6 text-right font-bold">Acciones</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-[#164e4b]/40 text-sm">
              <template v-if="sectorStore.sectorList.length > 0">
                <tr 
                  v-for="sector in sectorStore.sectorList" 
                  :key="sector.sector_id" 
                  class="hover:bg-[#3bf4c7]/5 transition-all duration-150 cursor-pointer group"
                  @click="openViewModal(sector)"
                >
                  <td class="py-3.5 px-4 pl-6 font-mono font-bold text-white group-hover:text-[#3bf4c7] transition-colors">
                    #{{ sector.sector_id }}
                  </td>
                  <td class="py-3.5 px-4 font-semibold text-white">
                    {{ sector.nombre }}
                  </td>
                  <td class="py-3.5 px-4 text-[#cbd5e1] font-medium max-w-xs truncate">
                    {{ sector.descripcion || 'Sin descripción' }}
                  </td>
                  <td class="py-3.5 px-4">
                    <div v-if="sector.jefes && sector.jefes.length > 0" class="flex flex-wrap gap-1">
                      <span 
                        v-for="jefe in sector.jefes" 
                        :key="jefe.user_id" 
                        class="inline-block px-2.5 py-0.5 rounded-full text-xs font-semibold bg-[#134642] text-[#3bf4c7] border border-[#164e4b]"
                      >
                        {{ jefe.nombre_completo }}
                      </span>
                    </div>
                    <span v-else class="text-xs text-gray-400 italic">Sin jefe asignado</span>
                  </td>
                  <td class="py-3.5 px-4">
                    <span v-if="sector.activo" class="inline-block px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-950/80 text-emerald-400 border border-emerald-800 shadow-sm">Activo</span>
                    <span v-else class="inline-block px-2.5 py-0.5 rounded-full text-xs font-semibold bg-red-950/80 text-red-400 border border-red-800 shadow-sm">Inactivo</span>
                  </td>
                  <td class="py-3.5 px-4 pr-6 text-right" @click.stop>
                    <div class="inline-flex items-center gap-2">
                      <button 
                        v-if="authStore.hasPermission('sector_update')" 
                        type="button" 
                        class="p-2 text-[#3bf4c7] bg-[#051614] border border-[#164e4b] hover:bg-[#164e4b] rounded-xl transition-all shadow-sm cursor-pointer active:scale-90" 
                        @click="openEditModal(sector)" 
                        title="Editar"
                      >
                        <i class="bi bi-pencil text-sm"></i>
                      </button>
                      
                      <button 
                        v-if="authStore.hasPermission('sector_destroy')" 
                        type="button" 
                        class="p-2 text-red-400 bg-[#051614] border border-red-900/40 hover:bg-red-950/50 rounded-xl transition-all shadow-sm cursor-pointer active:scale-90" 
                        @click="openDeleteModal(sector)" 
                        title="Eliminar / Dar de baja"
                      >
                        <i class="bi bi-trash-fill text-sm"></i>
                      </button>
                    </div>
                  </td>
                </tr>
              </template>
              <template v-else>
                <tr>
                  <td colspan="6" class="text-center py-10 text-gray-400 italic">
                    No se encontraron sectores registrados con los filtros aplicados.
                  </td>
                </tr>
              </template>
            </tbody>
          </table>
        </div>

        <!-- VISTA DE TARJETAS (móvil) -->
        <div class="block md:hidden p-4 space-y-3">
          <template v-if="sectorStore.sectorList.length > 0">
            <div 
              v-for="sector in sectorStore.sectorList" 
              :key="sector.sector_id" 
              class="bg-[#051614] border border-[#164e4b] rounded-xl p-4 shadow-md space-y-3 relative active:border-[#3bf4c7] transition-all"
              @click="openViewModal(sector)"
            >
              <div class="flex justify-between items-start gap-2">
                <div>
                  <span class="text-xs font-mono text-[#3bf4c7] font-bold">ID: #{{ sector.sector_id }}</span>
                  <h4 class="text-white font-bold text-base m-0 mt-0.5">{{ sector.nombre }}</h4>
                </div>
                <div>
                  <span v-if="sector.activo" class="inline-block px-2.5 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-950 text-emerald-400 border border-emerald-800">Activo</span>
                  <span v-else class="inline-block px-2.5 py-0.5 rounded-full text-[10px] font-semibold bg-red-950 text-red-400 border border-red-800">Inactivo</span>
                </div>
              </div>

              <p class="text-xs text-gray-300 m-0 line-clamp-2">
                {{ sector.descripcion || 'Sin descripción' }}
              </p>

              <div class="pt-2 border-t border-[#164e4b]/60 text-xs">
                <span class="text-[#94a3b8] block mb-1">Jefes de Servicio:</span>
                <div v-if="sector.jefes && sector.jefes.length > 0" class="flex flex-wrap gap-1">
                  <span 
                    v-for="jefe in sector.jefes" 
                    :key="jefe.user_id"
                    class="px-2 py-0.5 rounded-md bg-[#134642] text-[#3bf4c7] text-[11px]"
                  >
                    {{ jefe.nombre_completo }}
                  </span>
                </div>
                <span v-else class="text-gray-400 italic">Sin jefe asignado</span>
              </div>

              <div class="flex justify-end gap-2 pt-2 border-t border-[#164e4b]/60" @click.stop>
                <button 
                  v-if="authStore.hasPermission('sector_update')" 
                  type="button" 
                  class="px-3 py-1 text-xs font-medium text-[#3bf4c7] border border-[#164e4b] rounded-lg hover:bg-[#164e4b]/40 cursor-pointer flex items-center gap-1" 
                  @click="openEditModal(sector)"
                >
                  <i class="bi bi-pencil"></i> Editar
                </button>
                
                <button 
                  v-if="authStore.hasPermission('sector_destroy')" 
                  type="button" 
                  class="px-3 py-1 text-xs font-medium text-red-400 border border-red-900/50 rounded-lg hover:bg-red-950/40 cursor-pointer flex items-center gap-1" 
                  @click="openDeleteModal(sector)"
                >
                  <i class="bi bi-trash-fill"></i> Baja
                </button>
              </div>
            </div>
          </template>
          <template v-else>
            <div class="text-center py-6 text-gray-400 text-sm">
              No se encontraron registros de sectores.
            </div>
          </template>
        </div>

        <!-- PAGINACIÓN Y FOOTER -->
        <footer class="bg-[#051614]/70 py-3.5 px-5 border-t border-[#164e4b] flex flex-col sm:flex-row justify-between items-center gap-3">
          <div class="flex items-center gap-2">
            <label for="selectPerPage" class="text-xs text-[#cbd5e1] mb-0 font-medium">Mostrar:</label>
            <select 
              id="selectPerPage" 
              class="bg-[#051614] border border-[#164e4b] text-white text-xs rounded-xl px-3 py-1.5 focus:outline-none focus:border-[#3bf4c7] cursor-pointer" 
              v-model="sectorStore.perPage" 
              @change="loadData"
            >
              <option value="5">5</option>
              <option value="10">10</option>
              <option value="15">15</option>
              <option value="20">20</option>
              <option value="25">25</option>
            </select>
            <span class="text-xs text-gray-400">registros</span>
          </div>

          <nav v-if="sectorStore.totalPages > 1" class="m-0">
            <ul class="flex items-center gap-1.5 m-0 list-none">
              <li>
                <button 
                  class="px-3 py-1.5 text-xs font-medium rounded-xl bg-[#051614] border border-[#164e4b] text-white hover:bg-[#164e4b]/60 disabled:opacity-40 cursor-pointer transition-all active:scale-95"
                  :disabled="sectorStore.currentPage === 1"
                  @click="changePage(sectorStore.currentPage - 1)"
                >
                  <i class="bi bi-chevron-left mr-1"></i> Anterior
                </button>
              </li>
              <li v-for="page_num in sectorStore.totalPages" :key="page_num">
                <button 
                  class="px-3 py-1.5 text-xs font-bold rounded-xl border transition-all cursor-pointer active:scale-95"
                  :class="page_num === sectorStore.currentPage ? 'bg-[#3bf4c7] text-[#051614] border-[#3bf4c7] shadow-sm' : 'bg-[#051614] border-[#164e4b] text-white hover:bg-[#164e4b]/60'"
                  @click="changePage(page_num)"
                >
                  {{ page_num }}
                </button>
              </li>
              <li>
                <button 
                  class="px-3 py-1.5 text-xs font-medium rounded-xl bg-[#051614] border border-[#164e4b] text-white hover:bg-[#164e4b]/60 disabled:opacity-40 cursor-pointer transition-all active:scale-95"
                  :disabled="sectorStore.currentPage === sectorStore.totalPages"
                  @click="changePage(sectorStore.currentPage + 1)"
                >
                  Siguiente <i class="bi bi-chevron-right ml-1"></i>
                </button>
              </li>
            </ul>
          </nav>
        </footer>

      </section>

    </div>

    <!-- Modales -->
    <SectorModal 
      :is-open="isSectorModalOpen" 
      :mode="modalMode" 
      :sector-data="selectedSector" 
      :metadata="metadata"
      @close="isSectorModalOpen = false"
      @save="handleSaveSector"
    />  

    <SectorDetailModal 
      :is-open="isDetailModalOpen" 
      :sector="selectedSector" 
      @close="isDetailModalOpen = false"
    />

    <!-- Modal de Mensaje de Confirmación / Alertas -->
    <ConfirmationModal 
      :is-open="isConfirmationModalOpen" 
      :title="confirmationTitle" 
      :message="confirmationMessage" 
      :is-error="confirmationIsError"
      @close="isConfirmationModalOpen = false"
    />
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue';
import { useSectorStore } from '../../stores/sectorStore';
import { useAuthStore } from '../../stores/authStore';
import api from '../../services/api';
import { sectorService } from '../../services/sectorService';

import SectorModal from './SectorModal.vue';
import SectorDetailModal from './SectorDetailModal.vue';
import SectorFilters from './SectorFilters.vue';
import ConfirmationModal from './ConfirmationModal.vue'; // Comparte o importa tu ConfirmationModal

const sectorStore = useSectorStore();
const authStore = useAuthStore();

const filters = reactive({
  nombre: '',
  estado: 'activo',
  jefe_id: ''
});

const metadata = reactive({
  jefes_filtro: []
});

// Estados para los modales
const isSectorModalOpen = ref(false);
const isDetailModalOpen = ref(false);
const modalMode = ref('create'); // 'create', 'edit', 'delete'
const selectedSector = ref(null);

// Estados para el Modal de Confirmación
const isConfirmationModalOpen = ref(false);
const confirmationTitle = ref('');
const confirmationMessage = ref('');
const confirmationIsError = ref(false);

const showConfirmation = (title, message, isError = false) => {
  confirmationTitle.value = title;
  confirmationMessage.value = message;
  confirmationIsError.value = isError;
  isConfirmationModalOpen.value = true;
};

// Cargar el listado principal y obtener los jefes del filtro (provenientes de /api/sectors)
const loadData = async () => {
  const queryParams = { estado: filters.estado };
  if (filters.nombre) queryParams.nombre = filters.nombre;
  if (filters.jefe_id) queryParams.jefe_id = filters.jefe_id;

  try {
    const responseData = await sectorStore.fetchSectors(queryParams);
    if (responseData && responseData.jefes_filtro) {
      //  Actualiza la reactividad para que el selector del filtro y del modal se pueblen
      metadata.jefes_filtro = responseData.jefes_filtro;
    }
  } catch (error) {
    console.error('Error al cargar sectores:', error);
  }
};

const debouncedFetch = () => {
  sectorStore.currentPage = 1;
  loadData();
};

const changePage = (page) => {
  sectorStore.setPage(page);
  loadData();
};

const resetFilters = () => {
  filters.nombre = '';
  filters.estado = 'activo';
  filters.jefe_id = '';
  sectorStore.currentPage = 1;
  loadData();
};

// Modales
const openCreateModal = () => {
  modalMode.value = 'create';
  selectedSector.value = null;
  isSectorModalOpen.value = true;
};

const openEditModal = (sector) => {
  modalMode.value = 'edit';
  selectedSector.value = sector;
  isSectorModalOpen.value = true;
};

const openDeleteModal = (sector) => {
  modalMode.value = 'delete';
  selectedSector.value = sector;
  isSectorModalOpen.value = true;
};

const openViewModal = (sector) => {
  selectedSector.value = sector;
  isDetailModalOpen.value = true;
};

const handleSaveSector = async ({ mode, data }) => {
  try {
    if (mode === 'create') {
      const res = await sectorService.create(data);
      showConfirmation('¡Sector Creado!', res.message || 'El sector ha sido registrado con éxito.');
    } else if (mode === 'edit') {
      const res = await sectorService.update(selectedSector.value.sector_id, data);
      showConfirmation('¡Modificación Exitosa!', res.message || 'Los datos del sector se actualizaron correctamente.');
    } else if (mode === 'delete') {
      const res = await sectorService.remove(selectedSector.value.sector_id);
      showConfirmation('¡Operación Exitosa!', res.message || 'El sector ha sido procesado correctamente.');
    }
    isSectorModalOpen.value = false;
    loadData();
  } catch (error) {
    const errorMsg = error.response?.data?.error || 'Ocurrió un error al procesar la solicitud del sector.';
    showConfirmation('Error en la Operación', errorMsg, true);
  }
};

onMounted(() => {
  loadData();
});
</script>

<style scoped>
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(6px); }
  to { opacity: 1; transform: translateY(0); }
}

.animate-fadeIn {
  animation: fadeIn 0.3s ease-out forwards;
}
</style>
<!-- src/modules/summaries/SummariesView.vue -->
<template>
  <div class="p-4 md:p-6 space-y-6 text-[#e2e8f0] animate-fadeIn">
    <div class="space-y-6">
      
      <!-- ENCABEZADO Y ACCIONES -->
      <header class="bg-[#0d3330] border border-[#164e4b] rounded-2xl shadow-xl p-5 flex flex-col sm:flex-row justify-between items-sm-center gap-4 transition-all duration-300 hover:border-[#3bf4c7]/30">
        <div>
          <h5 class="text-xl font-bold text-white mb-1 tracking-tight">Resúmenes y Reportes</h5>
          <p class="text-[#cbd5e1] text-sm m-0">Métricas analíticas de solicitudes, autorizaciones y entregas de comida.</p>
        </div>
        <div class="flex items-center gap-2">
          <!-- Botón Exportar a CSV (Sólo visible si tiene el rol o permiso adecuado) -->
          <button 
            v-if="canExportCsv" 
            type="button" 
            class="px-4 py-2 text-xs md:text-sm font-semibold text-white bg-[#051614] border border-[#164e4b] rounded-xl hover:bg-[#164e4b]/50 hover:border-[#3bf4c7]/50 transition-all duration-200 flex items-center gap-2 cursor-pointer shadow-sm active:scale-95 disabled:opacity-40" 
            :disabled="exportingCsv"
            @click="handleExportCsv"
          >
            <i v-if="!exportingCsv" class="bi bi-file-earmark-spreadsheet-fill text-[#3bf4c7]"></i>
            <div v-else class="w-4 h-4 border-2 border-[#3bf4c7] border-t-transparent rounded-full animate-spin"></div>
            {{ exportingCsv ? 'Generando CSV...' : 'Exportar CSV' }}
          </button>
        </div>
      </header>

      <!-- NAVEGACIÓN DE PESTAÑAS (SOLICITUDES / AUTORIZACIONES / ENTREGAS) -->
      <div class="flex flex-wrap gap-2 border-b border-[#164e4b] pb-3">
        <button 
          v-if="authStore.hasPermission('summary_requests_show')"
          type="button" 
          class="px-5 py-2.5 rounded-xl text-xs md:text-sm font-bold transition-all cursor-pointer flex items-center gap-2"
          :class="activeTab === 'requests' ? 'bg-[#3bf4c7] text-[#051614] shadow-md shadow-[#3bf4c7]/20' : 'bg-[#0d3330] text-gray-300 border border-[#164e4b] hover:bg-[#164e4b]/40'"
          @click="changeTab('requests')"
        >
          <i class="bi bi-card-checklist"></i> Solicitudes
        </button>

        <button 
          v-if="authStore.hasPermission('summary_autorizations_show')"
          type="button" 
          class="px-5 py-2.5 rounded-xl text-xs md:text-sm font-bold transition-all cursor-pointer flex items-center gap-2"
          :class="activeTab === 'authorizations' ? 'bg-[#3bf4c7] text-[#051614] shadow-md shadow-[#3bf4c7]/20' : 'bg-[#0d3330] text-gray-300 border border-[#164e4b] hover:bg-[#164e4b]/40'"
          @click="changeTab('authorizations')"
        >
          <i class="bi bi-check-circle"></i> Autorizaciones
        </button>

        <button 
          v-if="authStore.hasPermission('summary_deliveries_show')"
          type="button" 
          class="px-5 py-2.5 rounded-xl text-xs md:text-sm font-bold transition-all cursor-pointer flex items-center gap-2"
          :class="activeTab === 'deliveries' ? 'bg-[#3bf4c7] text-[#051614] shadow-md shadow-[#3bf4c7]/20' : 'bg-[#0d3330] text-gray-300 border border-[#164e4b] hover:bg-[#164e4b]/40'"
          @click="changeTab('deliveries')"
        >
          <i class="bi bi-box-seam"></i> Entregas
        </button>
      </div>

      <!-- PANEL DE FILTROS -->
      <SummaryFilters 
        v-model:filters="filters" 
        :metadata="metadata" 
        @filter="loadData" 
        @reset="resetFilters" 
        @debounced-fetch="debouncedFetch"
      />

      <!-- TABLA Y PAGINACIÓN -->
      <section class="bg-[#0d3330] border border-[#164e4b] rounded-2xl shadow-xl overflow-hidden">
        
        <div v-if="loading" class="flex flex-col items-center justify-center py-16 gap-3 text-[#3bf4c7]">
          <div class="w-8 h-8 border-3 border-[#3bf4c7] border-t-transparent rounded-full animate-spin"></div>
          <span class="text-xs font-semibold">Procesando consulta y construyendo reporte...</span>
        </div>

        <SummaryTable 
          v-else
          :active-tab="activeTab" 
          :resumen-data="summaryStore.resumenList"
        />

        <!-- FOOTER Y PAGINACIÓN -->
        <footer class="bg-[#051614]/70 py-3.5 px-5 border-t border-[#164e4b] flex flex-col sm:flex-row justify-between items-center gap-3">
          <div class="flex items-center gap-2">
            <label for="selectPerPage" class="text-xs text-[#cbd5e1] mb-0 font-medium">Mostrar:</label>
            <select 
              id="selectPerPage" 
              class="bg-[#051614] border border-[#164e4b] text-white text-xs rounded-xl px-3 py-1.5 focus:outline-none focus:border-[#3bf4c7] cursor-pointer" 
              v-model="summaryStore.perPage" 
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

          <nav v-if="summaryStore.totalPages > 1" class="m-0">
            <ul class="flex items-center gap-1.5 m-0 list-none">
              <li>
                <button 
                  class="px-3 py-1.5 text-xs font-medium rounded-xl bg-[#051614] border border-[#164e4b] text-white hover:bg-[#164e4b]/60 disabled:opacity-40 cursor-pointer transition-all active:scale-95"
                  :disabled="summaryStore.currentPage === 1"
                  @click="changePage(summaryStore.currentPage - 1)"
                >
                  <i class="bi bi-chevron-left mr-1"></i> Anterior
                </button>
              </li>
              <li v-for="page_num in summaryStore.totalPages" :key="page_num">
                <button 
                  class="px-3 py-1.5 text-xs font-bold rounded-xl border transition-all cursor-pointer active:scale-95"
                  :class="page_num === summaryStore.currentPage ? 'bg-[#3bf4c7] text-[#051614] border-[#3bf4c7] shadow-sm' : 'bg-[#051614] border-[#164e4b] text-white hover:bg-[#164e4b]/60'"
                  @click="changePage(page_num)"
                >
                  {{ page_num }}
                </button>
              </li>
              <li>
                <button 
                  class="px-3 py-1.5 text-xs font-medium rounded-xl bg-[#051614] border border-[#164e4b] text-white hover:bg-[#164e4b]/60 disabled:opacity-40 cursor-pointer transition-all active:scale-95"
                  :disabled="summaryStore.currentPage === summaryStore.totalPages"
                  @click="changePage(summaryStore.currentPage + 1)"
                >
                  Siguiente <i class="bi bi-chevron-right ml-1"></i>
                </button>
              </li>
            </ul>
          </nav>
        </footer>

      </section>

    </div>

    <!-- Modal de Alerta / Confirmación -->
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
import { ref, reactive, computed, onMounted } from 'vue';
import { useSummaryStore } from '../../stores/summaryStore';
import { useAuthStore } from '../../stores/authStore';
import { summaryService } from '../../services/summaryService';

import SummaryFilters from './SummaryFilters.vue';
import SummaryTable from './SummaryTable.vue';
import ConfirmationModal from './ConfirmationModal.vue';

const summaryStore = useSummaryStore();
const authStore = useAuthStore();

const activeTab = ref('requests'); // 'requests', 'authorizations', 'deliveries'
const loading = ref(false);
const exportingCsv = ref(false);

const filters = reactive({
  agrupamiento: '',
  fecha_desde: '',
  fecha_hasta: '',
  sector: '',
  tipo_comida: '',
  estado: '',
  tipo_menu: '',
  condicion: ''
});

const metadata = reactive({
  sectores: [],
  tipos_menu: []
});

// Modal de alerta o mensaje de error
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

// Rol requerido según backend para la descarga CSV
const canExportCsv = computed(() => {
  return authStore.user?.rol?.nombre === 'Servicio de Alimentación';
});

// Cargar los metadatos para sectores y tipos de menú
const fetchMetadata = async () => {
  try {
    const data = await summaryService.getMetadata();
    metadata.sectores = data.sectores || [];
    metadata.tipos_menu = data.tipos_menu || [];
  } catch (error) {
    console.error('Error al cargar metadatos de resúmenes', error);
  }
};

// Carga principal según la pestaña activa
const loadData = async () => {
  loading.value = true;
  const queryParams = {};

  if (filters.agrupamiento) queryParams.agrupamiento = filters.agrupamiento;
  if (filters.fecha_desde) queryParams.fecha_desde = filters.fecha_desde;
  if (filters.fecha_hasta) queryParams.fecha_hasta = filters.fecha_hasta;
  if (filters.sector) queryParams.sector = filters.sector;
  if (filters.tipo_comida) queryParams.tipo_comida = filters.tipo_comida;
  if (filters.estado) queryParams.estado = filters.estado;
  if (filters.tipo_menu) queryParams.tipo_menu = filters.tipo_menu;
  if (filters.condicion) queryParams.condicion = filters.condicion;

  try {
    await summaryStore.fetchSummary(activeTab.value, queryParams);
  } catch (error) {
    const responseBody = error.response?.data;
    const errorMsg = (typeof responseBody === 'object' && responseBody !== null
      ? responseBody.error || responseBody.message
      : null)
      || (error.response?.status
        ? `El servidor respondió con HTTP ${error.response.status}. ${error.message}`
        : error.message)
      || 'Error al obtener los datos del reporte.';
    showConfirmation('Error al Cargar Datos', errorMsg, true);
  } finally {
    loading.value = false;
  }
};

const changeTab = (tab) => {
  activeTab.value = tab;
  summaryStore.currentPage = 1;
  loadData();
};

const debouncedFetch = () => {
  summaryStore.currentPage = 1;
  loadData();
};

const changePage = (page) => {
  summaryStore.setPage(page);
  loadData();
};

const resetFilters = () => {
  filters.agrupamiento = '';
  filters.fecha_desde = '';
  filters.fecha_hasta = '';
  filters.sector = '';
  filters.tipo_comida = '';
  filters.estado = '';
  filters.tipo_menu = '';
  filters.condicion = '';
  summaryStore.currentPage = 1;
  loadData();
};

// Descarga de archivo CSV consumiendo el parámetro "formato=csv"
const handleExportCsv = async () => {
  exportingCsv.value = true;
  const queryParams = { formato: 'csv' };

  if (filters.agrupamiento) queryParams.agrupamiento = filters.agrupamiento;
  if (filters.fecha_desde) queryParams.fecha_desde = filters.fecha_desde;
  if (filters.fecha_hasta) queryParams.fecha_hasta = filters.fecha_hasta;
  if (filters.sector) queryParams.sector = filters.sector;
  if (filters.tipo_comida) queryParams.tipo_comida = filters.tipo_comida;
  if (filters.estado) queryParams.estado = filters.estado;
  if (filters.tipo_menu) queryParams.tipo_menu = filters.tipo_menu;
  if (filters.condicion) queryParams.condicion = filters.condicion;

  try {
    await summaryService.downloadCsv(activeTab.value, queryParams);
  } catch (error) {
    const errorMsg = error.response?.data?.error || 'Ocurrió un problema al intentar descargar el archivo CSV.';
    showConfirmation('Error en Exportación', errorMsg, true);
  } finally {
    exportingCsv.value = false;
  }
};

onMounted(() => {
  fetchMetadata();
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
<!-- src/modules/summaries/SummariesView.vue -->
<template>
  <div 
    @mousemove="handleMouseMove"
    class="p-4 md:p-6 space-y-6 text-hospital-text animate-fadeIn relative min-h-full overflow-hidden"
  >
    <!-- FONDO INTERACTIVO AVANZADO -->
    <div class="absolute inset-0 app-grid pointer-events-none z-0"></div>
    <div 
      class="pointer-events-none fixed inset-0 transition-opacity duration-300 z-0"
      :style="{
        background: `radial-gradient(600px circle at ${mouseX}px ${mouseY}px, var(--spotlight), transparent 40%)`
      }"
    ></div>
    <div class="absolute top-10 left-10 w-72 h-72 bg-hospital-accent/10 rounded-full blur-[100px] pointer-events-none animate-float-slow z-0"></div>
    <div class="absolute bottom-10 right-10 w-96 h-96 bg-hospital-border/40 rounded-full blur-[120px] pointer-events-none animate-float-reverse z-0"></div>

    <div class="relative z-10 space-y-6">
      
      <!-- ENCABEZADO Y ACCIONES -->
      <header class="anim-rise bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-2xl shadow-xl p-5 relative z-20 flex flex-col sm:flex-row justify-between sm:items-center gap-4 transition-all duration-300 hover:border-hospital-accent/30 hover:shadow-2xl" style="--d: 0ms">
        <div>
          <h5 class="text-xl font-bold text-hospital-strong mb-1 tracking-tight">{{ viewHeader.title }}</h5>
          <p class="text-hospital-subtle text-sm m-0">{{ viewHeader.subtitle }}</p>
        </div>
        <div v-if="canExport" class="flex items-center gap-2 w-full sm:w-auto">
          <!-- Selector de exportación -->
          <div ref="exportMenuRef" class="relative w-full sm:w-auto">
            <button
              type="button"
              class="btn-fx w-full sm:w-auto px-4 py-2 text-xs md:text-sm font-semibold text-hospital-strong bg-hospital-primary border border-hospital-border rounded-xl hover:bg-hospital-border/50 hover:border-hospital-accent/50 transition-all duration-200 flex items-center justify-center gap-2 cursor-pointer shadow-sm active:scale-95"
              :class="isExportOpen ? 'border-hospital-accent/60 bg-hospital-border/40' : ''"
              aria-haspopup="menu"
              :aria-expanded="isExportOpen"
              @click="isExportOpen = !isExportOpen"
            >
              <i class="bi bi-download text-hospital-accent"></i>
              Exportar
              <i class="bi bi-chevron-down text-[10px] transition-transform duration-300" :class="{ 'rotate-180': isExportOpen }"></i>
            </button>

            <Transition name="export-menu">
              <div
                v-if="isExportOpen"
                role="menu"
                class="export-menu absolute right-0 mt-2 w-full sm:w-72 z-30 bg-hospital-secondary border border-hospital-border rounded-xl overflow-hidden p-2 space-y-1"
              >
                <p class="px-3 pt-2 pb-1 text-[11px] font-bold uppercase tracking-wider text-hospital-muted m-0">Exportar como</p>
                        
                <!-- Botón CSV -->
                <button
                  type="button"
                  role="menuitem"
                  class="w-full text-left px-3 py-2 text-sm text-hospital-strong rounded-lg hover:bg-hospital-soft/60 transition-colors flex items-center gap-2.5 cursor-pointer"
                  @click="exportReport('csv')"
                >
                  <i class="bi bi-file-earmark-spreadsheet text-hospital-accent"></i> CSV
                </button>
              
                <!-- Botón Excel (XLSX) -->
                <button
                  type="button"
                  role="menuitem"
                  class="w-full text-left px-3 py-2 text-sm text-hospital-strong rounded-lg hover:bg-hospital-soft/60 transition-colors flex items-center gap-2.5 cursor-pointer"
                  @click="exportReport('xlsx')"
                >
                  <i class="bi bi-file-earmark-excel text-hospital-accent"></i> Excel (XLSX)
                </button>
              
                <!-- Botón PDF -->
                <button
                  type="button"
                  role="menuitem"
                  class="w-full text-left px-3 py-2 text-sm text-hospital-strong rounded-lg hover:bg-hospital-soft/60 transition-colors flex items-center gap-2.5 cursor-pointer"
                  @click="exportReport('pdf')"
                >
                  <i class="bi bi-file-earmark-pdf text-hospital-accent"></i> PDF
                </button>
              </div>
            </Transition>
          </div>
        </div>
      </header>

      <!-- NAVEGACIÓN DE PESTAÑAS (COMPARATIVA GENERAL / SOLICITUDES / AUTORIZACIONES / ENTREGAS) -->
      <div class="anim-rise flex flex-wrap gap-2 border-b border-hospital-border pb-3" style="--d: 60ms">
        <button 
          v-if="isFoodServiceScope"
          type="button" 
          class="btn-fx px-5 py-2.5 rounded-xl text-xs md:text-sm font-bold transition-all cursor-pointer flex items-center gap-2"
          :class="activeTab === 'comparison' ? 'bg-hospital-accent text-hospital-on-accent shadow-md shadow-hospital-accent/20' : 'bg-hospital-secondary text-hospital-subtle border border-hospital-border hover:bg-hospital-border/40 hover:text-hospital-strong'"
          @click="changeTab('comparison')"
        >
          <i class="bi bi-bar-chart-steps"></i> Comparativa General
        </button>

        <button 
          v-if="canViewRequests"
          type="button" 
          class="btn-fx px-5 py-2.5 rounded-xl text-xs md:text-sm font-bold transition-all cursor-pointer flex items-center gap-2"
          :class="activeTab === 'requests' ? 'bg-hospital-accent text-hospital-on-accent shadow-md shadow-hospital-accent/20' : 'bg-hospital-secondary text-hospital-subtle border border-hospital-border hover:bg-hospital-border/40 hover:text-hospital-strong'"
          @click="changeTab('requests')"
        >
          <i class="bi bi-card-checklist"></i> Solicitudes
        </button>

        <button 
          v-if="canViewAuthorizations"
          type="button" 
          class="btn-fx px-5 py-2.5 rounded-xl text-xs md:text-sm font-bold transition-all cursor-pointer flex items-center gap-2"
          :class="activeTab === 'authorizations' ? 'bg-hospital-accent text-hospital-on-accent shadow-md shadow-hospital-accent/20' : 'bg-hospital-secondary text-hospital-subtle border border-hospital-border hover:bg-hospital-border/40 hover:text-hospital-strong'"
          @click="changeTab('authorizations')"
        >
          <i class="bi bi-check-circle"></i> Autorizaciones
        </button>

        <button 
          v-if="canViewDeliveries"
          type="button" 
          class="btn-fx px-5 py-2.5 rounded-xl text-xs md:text-sm font-bold transition-all cursor-pointer flex items-center gap-2"
          :class="activeTab === 'deliveries' ? 'bg-hospital-accent text-hospital-on-accent shadow-md shadow-hospital-accent/20' : 'bg-hospital-secondary text-hospital-subtle border border-hospital-border hover:bg-hospital-border/40 hover:text-hospital-strong'"
          @click="changeTab('deliveries')"
        >
          <i class="bi bi-box-seam"></i> Entregas
        </button>
      </div>

      <!-- PANEL DE FILTROS -->
      <SummaryFilters 
        :key="filterKey"
        class="anim-rise"
        style="--d: 120ms"
        v-model:filters="filters" 
        :metadata="metadata"
        :lock-sector="isSectorLocked"
        :locked-sector-name="userSectorName"
        @filter="loadData" 
        @reset="resetFilters" 
        @debounced-fetch="debouncedFetch"
      />

      <!-- TABLA Y PAGINACIÓN -->
      <section class="anim-rise bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-2xl shadow-xl overflow-hidden" style="--d: 180ms">
        
        <div v-if="loading" class="flex flex-col items-center justify-center py-16 gap-3 text-hospital-accent">
          <div class="w-8 h-8 border-3 border-hospital-accent border-t-transparent rounded-full animate-spin"></div>
          <span class="text-xs font-semibold">Procesando consulta y construyendo reporte...</span>
        </div>

        <SummaryTable 
          v-else
          :active-tab="activeTab" 
          :resumen-data="summaryStore.resumenList"
          :totales="summaryStore.totales"
          :agrupamiento="filters.agrupamiento"
          :metadata="metadata"
        />

        <!-- FOOTER Y PAGINACIÓN -->
        <footer class="bg-hospital-primary/70 py-3.5 px-5 border-t border-hospital-border flex flex-col sm:flex-row justify-between items-center gap-3">
          <div class="flex items-center gap-2">
            <label for="selectPerPage" class="text-xs text-hospital-subtle mb-0 font-medium">Mostrar:</label>
            <select 
              id="selectPerPage" 
              class="bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3 py-1.5 focus:outline-none focus:border-hospital-accent cursor-pointer transition-all" 
              v-model="summaryStore.perPage" 
              @change="loadData"
            >
              <option value="5">5</option>
              <option value="10">10</option>
              <option value="15">15</option>
              <option value="20">20</option>
              <option value="25">25</option>
            </select>
            <span class="text-xs text-hospital-muted">registros</span>
          </div>

          <nav v-if="summaryStore.totalPages > 1" class="m-0">
            <ul class="flex items-center gap-1.5 m-0 list-none">
              <li>
                <button 
                  class="page-btn px-3 py-1.5 text-xs font-medium rounded-xl bg-hospital-primary border border-hospital-border text-hospital-strong hover:bg-hospital-border/60 disabled:opacity-40 cursor-pointer transition-all active:scale-95"
                  :disabled="summaryStore.currentPage === 1"
                  @click="changePage(summaryStore.currentPage - 1)"
                >
                  <i class="bi bi-chevron-left mr-1"></i> Anterior
                </button>
              </li>
              <li v-for="page_num in summaryStore.totalPages" :key="page_num">
                <button 
                  class="page-btn px-3 py-1.5 text-xs font-bold rounded-xl border transition-all cursor-pointer active:scale-95"
                  :class="page_num === summaryStore.currentPage ? 'page-active bg-hospital-accent text-hospital-on-accent border-hospital-accent shadow-sm' : 'bg-hospital-primary border-hospital-border text-hospital-strong hover:bg-hospital-border/60'"
                  @click="changePage(page_num)"
                >
                  {{ page_num }}
                </button>
              </li>
              <li>
                <button 
                  class="page-btn px-3 py-1.5 text-xs font-medium rounded-xl bg-hospital-primary border border-hospital-border text-hospital-strong hover:bg-hospital-border/60 disabled:opacity-40 cursor-pointer transition-all active:scale-95"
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
import { ref, reactive, computed, watch, onMounted, onBeforeUnmount } from 'vue';
import { useSummaryStore } from '../../stores/summaryStore';
import { useAuthStore } from '../../stores/authStore';
import { summaryService } from '../../services/summaryService';

import SummaryFilters from './SummaryFilters.vue';
import SummaryTable from './SummaryTable.vue';
import ConfirmationModal from './ConfirmationModal.vue';

const summaryStore = useSummaryStore();
const authStore = useAuthStore();

// Permisos reactivos
const canViewRequests = computed(() => authStore.hasPermission('summary_requests_show'));
const canViewAuthorizations = computed(() => authStore.hasPermission('summary_autorizations_show'));
const canViewDeliveries = computed(() => authStore.hasPermission('summary_deliveries_show'));

// Servicio de Alimentación tiene acceso global / autorizaciones, comparativa y exportación
const isFoodServiceScope = computed(() =>
  (canViewRequests.value && canViewDeliveries.value) || canViewAuthorizations.value
);

// Solo Servicio de Alimentación ve el botón Exportar
const canExport = computed(() => isFoodServiceScope.value);

// Bloqueo y preselección de sector para Jefe de Servicio
const isSectorLocked = computed(() =>
  authStore.userRole === 'Jefe de Servicio' || (!isFoodServiceScope.value && canViewRequests.value)
);

const metadata = reactive({
  sectores: [],
  tipos_menu: []
});

// Nombre del sector del usuario logueado (soporta string u objeto en authStore.user)
const userSectorName = computed(() => {
  const s = authStore.user?.sector ?? authStore.user?.sectorNombre ?? authStore.user?.sector_nombre;
  if (!s) return '';
  return typeof s === 'object' ? (s.nombre || '') : String(s);
});

// Resuelve el ID del sector buscando primero en user y si no, macheando por nombre en metadata.sectores
const resolvedUserSectorId = computed(() => {
  const directId = authStore.user?.sector_id ?? authStore.user?.sectorId ?? authStore.user?.sector?.id;
  if (directId !== undefined && directId !== null && directId !== '') {
    return String(directId);
  }
  if (userSectorName.value && metadata.sectores.length > 0) {
    const match = metadata.sectores.find(
      (sec) => sec.nombre?.trim().toLowerCase() === userSectorName.value.trim().toLowerCase()
    );
    if (match) return String(match.id);
  }
  return '';
});

// Título y subtítulo dinámicos según los permisos del usuario
const viewHeader = computed(() => {
  if (isFoodServiceScope.value) {
    return {
      title: 'Reportes y Estadísticas',
      subtitle: 'Métricas analíticas de solicitudes, autorizaciones y entregas de comida.'
    };
  }
  if (canViewRequests.value) {
    return {
      title: 'Resumen pedidos',
      subtitle: 'Métricas analíticas de solicitudes de comida de su sector.'
    };
  }
  if (canViewDeliveries.value) {
    return {
      title: 'Resumen de entregas',
      subtitle: 'Métricas analíticas de entregas de comida realizadas.'
    };
  }
  return {
    title: 'Resúmenes y Reportes',
    subtitle: 'Métricas analíticas de solicitudes, autorizaciones y entregas de comida.'
  };
});

// Determina la primera pestaña permitida para el usuario actual
const getInitialTab = () => {
  if (isFoodServiceScope.value) return 'comparison';
  if (canViewRequests.value) return 'requests';
  if (canViewAuthorizations.value) return 'authorizations';
  if (canViewDeliveries.value) return 'deliveries';
  return 'requests';
};

const activeTab = ref(getInitialTab()); // 'comparison', 'requests', 'authorizations', 'deliveries'
const loading = ref(false);
const isExportOpen = ref(false);
const exportMenuRef = ref(null);

const filterKey = ref(0);

const filters = reactive({
  agrupamiento: 'sector',
  fecha_desde: '',
  fecha_hasta: '',
  sector: isSectorLocked.value && resolvedUserSectorId.value ? resolvedUserSectorId.value : '',
  tipo_comida: '',
  estado: '',
  tipo_menu: '',
  condicion: ''
});

// Coordenadas del mouse para el spotlight interactivo
const mouseX = ref(0);
const mouseY = ref(0);

const handleMouseMove = (e) => {
  mouseX.value = e.clientX;
  mouseY.value = e.clientY;
};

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

// Arma los parámetros de consulta solo con los filtros completados
const FILTER_KEYS = ['agrupamiento', 'fecha_desde', 'fecha_hasta', 'sector', 'tipo_comida', 'estado', 'tipo_menu', 'condicion'];
const buildQueryParams = (extra = {}) => {
  const params = { ...extra };
  for (const key of FILTER_KEYS) {
    if (filters[key]) params[key] = filters[key];
  }
  return params;
};

// Carga principal según la pestaña activa
const loadData = async () => {
  // Evita consultar una pestaña para la cual el usuario no tiene permiso
  if (activeTab.value === 'comparison' && !isFoodServiceScope.value) return;
  if (activeTab.value === 'requests' && !canViewRequests.value) return;
  if (activeTab.value === 'authorizations' && !canViewAuthorizations.value) return;
  if (activeTab.value === 'deliveries' && !canViewDeliveries.value) return;

  loading.value = true;
  const queryParams = buildQueryParams();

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

// Fija el sector del Jefe de Servicio apenas esté disponible en authStore o metadata
watch(
  [isSectorLocked, resolvedUserSectorId],
  ([locked, sectorId]) => {
    if (locked && sectorId && filters.sector !== sectorId) {
      filters.sector = sectorId;
      loadData();
    }
  },
  { immediate: true }
);

// Si los permisos se cargan/hidratan de forma asíncrona (ej. tras F5), ajusta la pestaña y recarga
watch(
  [canViewRequests, canViewAuthorizations, canViewDeliveries, isFoodServiceScope],
  () => {
    const allowedTabs = [];
    if (isFoodServiceScope.value) allowedTabs.push('comparison');
    if (canViewRequests.value) allowedTabs.push('requests');
    if (canViewAuthorizations.value) allowedTabs.push('authorizations');
    if (canViewDeliveries.value) allowedTabs.push('deliveries');

    if (allowedTabs.length > 0 && !allowedTabs.includes(activeTab.value)) {
      activeTab.value = allowedTabs[0];
      summaryStore.currentPage = 1;
      loadData();
    }
  },
  { immediate: true }
);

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
  filters.agrupamiento = 'sector';
  filters.fecha_desde = '';
  filters.fecha_hasta = '';
  filters.sector = isSectorLocked.value && resolvedUserSectorId.value ? resolvedUserSectorId.value : '';
  filters.tipo_comida = '';
  filters.estado = '';
  filters.tipo_menu = '';
  filters.condicion = '';

  filterKey.value++;

  summaryStore.currentPage = 1;
  loadData();
};

const exportReport = async (format) => {
  isExportOpen.value = false;
  try {
    const queryParams = buildQueryParams();
    await summaryService.downloadReport(activeTab.value, format, queryParams);
  } catch (error) {
    showConfirmation('Error de Exportación', error.message || 'Error al exportar el reporte.', true);
  }
};

// Cierre del menú al hacer clic afuera o presionar Escape
const onDocumentPointerDown = (e) => {
  if (isExportOpen.value && exportMenuRef.value && !exportMenuRef.value.contains(e.target)) {
    isExportOpen.value = false;
  }
};
const onDocumentKeydown = (e) => {
  if (e.key === 'Escape') isExportOpen.value = false;
};

onMounted(() => {
  activeTab.value = getInitialTab();
  if (isSectorLocked.value && resolvedUserSectorId.value) {
    filters.sector = resolvedUserSectorId.value;
  }
  fetchMetadata();
  loadData();
  document.addEventListener('pointerdown', onDocumentPointerDown);
  document.addEventListener('keydown', onDocumentKeydown);
});

onBeforeUnmount(() => {
  document.removeEventListener('pointerdown', onDocumentPointerDown);
  document.removeEventListener('keydown', onDocumentKeydown);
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

@keyframes rise {
  from { opacity: 0; transform: translateY(18px) scale(0.985); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}

.anim-rise {
  animation: rise 0.6s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  animation-delay: var(--d, 0ms);
}

.btn-fx {
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s, background-color 0.2s, border-color 0.2s;
}
.btn-fx:hover { transform: translateY(-2px); }
.btn-fx:active { transform: translateY(0) scale(0.95); }

/* Menú de exportación */
.export-menu { box-shadow: 0 12px 32px rgba(0, 0, 0, 0.25); transform-origin: top right; }
.export-menu-enter-active { transition: opacity 0.18s ease, transform 0.25s cubic-bezier(0.34, 1.4, 0.64, 1); }
.export-menu-leave-active { transition: opacity 0.12s ease, transform 0.12s ease; }
.export-menu-enter-from,
.export-menu-leave-to { opacity: 0; transform: translateY(-8px) scale(0.96); }

@media (prefers-reduced-motion: reduce) {
  .export-menu-enter-active, .export-menu-leave-active { transition: none; }
}

/* Animaciones de fondo interactivo */
@keyframes floatSlow {
  0%, 100% { transform: translate(0, 0) scale(1); }
  50% { transform: translate(40px, -30px) scale(1.1); }
}
@keyframes floatReverse {
  0%, 100% { transform: translate(0, 0) scale(1); }
  50% { transform: translate(-45px, 35px) scale(1.06); }
}
.animate-float-slow { animation: floatSlow 10s ease-in-out infinite; }
.animate-float-reverse { animation: floatReverse 12s ease-in-out infinite; }
</style>
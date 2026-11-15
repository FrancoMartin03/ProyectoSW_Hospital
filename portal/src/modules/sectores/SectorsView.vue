<!-- src/modules/sectors/SectorsView.vue -->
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
      
      <!-- ENCABEZADO -->
      <header class="anim-rise bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-2xl shadow-xl p-5 flex flex-col sm:flex-row justify-between items-sm-center gap-4 transition-all duration-300 hover:border-hospital-accent/30 hover:shadow-2xl" style="--d: 0ms">
        <div>
          <h5 class="text-xl font-bold text-hospital-strong mb-1 tracking-tight">Listado de Sectores</h5>
          <p class="text-hospital-subtle text-sm m-0">Administración de sectores de entrega y sus jefes asignados.</p>
        </div>
        <div class="flex items-center gap-2">
          <!-- Botón Nuevo Sector -->
          <button 
            v-if="authStore.hasPermission('sector_new')" 
            type="button" 
            class="btn-fx btn-shine relative overflow-hidden px-4 py-2 text-xs md:text-sm font-semibold text-hospital-on-accent bg-hospital-accent rounded-xl hover:bg-hospital-accent-hover transition-all duration-200 flex items-center gap-2 cursor-pointer shadow-md hover:shadow-hospital-accent/30 hover:shadow-lg active:scale-95" 
            @click="openCreateModal"
          >
            <i class="bi bi-plus-lg font-bold"></i> Nuevo Sector
          </button>
        </div>
      </header>

      <!-- PANEL DE FILTROS Y BÚSQUEDA -->
      <SectorFilters 
        class="anim-rise"
        style="--d: 90ms"
        v-model:filters="filters" 
        :metadata="metadata" 
        @filter="loadData" 
        @reset="resetFilters" 
        @debounced-fetch="debouncedFetch"
      />

      <section class="anim-rise bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-2xl shadow-xl overflow-hidden" style="--d: 180ms">
        
        <!-- VISTA DE TABLA (escritorio) -->
        <div class="hidden md:block overflow-x-auto">
          <table class="w-full text-left border-collapse">
            <thead>
              <tr class="bg-hospital-primary/80 text-xs uppercase tracking-wider text-hospital-accent border-b border-hospital-border">
                <th class="py-3.5 px-4 pl-6 font-bold">ID</th>
                <th class="py-3.5 px-4 font-bold">Nombre del Sector</th>
                <th class="py-3.5 px-4 font-bold">Descripción</th>
                <th class="py-3.5 px-4 font-bold">Jefes de Servicio</th>
                <th class="py-3.5 px-4 font-bold">Estado</th>
                <th class="py-3.5 px-4 pr-6 text-right font-bold">Acciones</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-hospital-border/40 text-sm">
              <template v-if="sectorStore.sectorList.length > 0">
                <tr 
                  v-for="(sector, index) in sectorStore.sectorList" 
                  :key="sector.sector_id" 
                  :style="{ '--i': index }"
                  class="row-fx hover:bg-hospital-accent/5 transition-all duration-150 group"
                >
                  <td class="py-3.5 px-4 pl-6 font-mono font-bold text-hospital-strong group-hover:text-hospital-accent transition-colors">
                    #{{ sector.sector_id }}
                  </td>
                  <td class="py-3.5 px-4 font-semibold text-hospital-strong">
                    <div class="flex items-center gap-2">
                      <span>{{ sector.nombre }}</span>
                      <span 
                        v-if="sector.es_residentes" 
                        class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-sky-950/80 text-sky-400 border border-sky-800"
                        title="Sector del sistema para Residentes"
                      >
                        <i class="bi bi-mortarboard"></i> Residentes
                      </span>
                    </div>
                  </td>
                  <td class="py-3.5 px-4 text-hospital-subtle font-medium max-w-xs truncate">
                    {{ sector.descripcion || 'Sin descripción' }}
                  </td>
                  <td class="py-3.5 px-4">
                    <div v-if="sector.jefes && sector.jefes.length > 0" class="flex flex-wrap gap-1">
                      <span 
                        v-for="jefe in sector.jefes" 
                        :key="jefe.user_id" 
                        class="inline-block px-2.5 py-0.5 rounded-full text-xs font-semibold bg-hospital-soft text-hospital-accent border border-hospital-border"
                      >
                        {{ jefe.nombre_completo }}
                      </span>
                    </div>
                    <span v-else class="text-xs text-hospital-muted italic">Sin jefe asignado</span>
                  </td>
                  <td class="py-3.5 px-4">
                    <span v-if="sector.activo" class="inline-block px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-950/80 light:bg-emerald-100 text-emerald-400 light:text-emerald-700 border border-emerald-800 light:border-emerald-300 shadow-sm">Activo</span>
                    <span v-else class="inline-block px-2.5 py-0.5 rounded-full text-xs font-semibold bg-red-950/80 light:bg-red-100 text-red-400 light:text-red-600 border border-red-800 light:border-red-300 shadow-sm">Inactivo</span>
                  </td>
                  <td class="py-3.5 px-4 pr-6 text-right" @click.stop>
                    <div class="inline-flex items-center gap-2">
                      <button 
                        v-if="authStore.hasPermission('sector_show')" 
                        type="button" 
                        class="icon-btn p-2 text-sky-400 light:text-sky-600 bg-hospital-primary border border-sky-900/40 light:border-sky-300 hover:bg-sky-950/50 light:hover:bg-sky-50 rounded-xl transition-all shadow-sm cursor-pointer active:scale-90" 
                        @click="openViewModal(sector)" 
                        title="Ver Detalle"
                      >
                        <i class="bi bi-eye text-sm"></i>
                      </button>
                      <button 
                        v-if="authStore.hasPermission('sector_update')" 
                        type="button" 
                        class="icon-btn p-2 text-hospital-accent bg-hospital-primary border border-hospital-border hover:bg-hospital-border rounded-xl transition-all shadow-sm cursor-pointer active:scale-90" 
                        @click="openEditModal(sector)" 
                        title="Editar"
                      >
                        <i class="bi bi-pencil text-sm"></i>
                      </button>
                      <button 
                        v-if="authStore.hasPermission('sector_destroy')" 
                        type="button" 
                        class="icon-btn p-2 rounded-xl transition-all shadow-sm"
                        :class="sector.es_residentes 
                          ? 'text-hospital-muted bg-hospital-primary/50 border border-hospital-border cursor-not-allowed opacity-50' 
                          : 'text-red-400 light:text-red-600 bg-hospital-primary border border-red-900/40 light:border-red-300 hover:bg-red-950/50 light:hover:bg-red-50 cursor-pointer active:scale-90'"
                        :disabled="sector.es_residentes"
                        @click="!sector.es_residentes && openDeleteModal(sector)" 
                        :title="sector.es_residentes ? 'El sector de residentes no se puede eliminar' : 'Eliminar / Dar de baja'"
                      >
                        <i class="bi bi-trash-fill text-sm"></i>
                      </button>
                    </div>
                  </td>
                </tr>
              </template>
              <template v-else>
                <tr>
                  <td colspan="6" class="text-center py-10 text-hospital-muted italic">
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
              class="bg-hospital-primary border border-hospital-border rounded-xl p-4 shadow-md space-y-3 relative active:border-hospital-accent transition-all"
            >
              <div class="flex justify-between items-start gap-2">
                <div>
                  <span class="text-xs font-mono text-hospital-accent font-bold">ID: #{{ sector.sector_id }}</span>
                  <h4 class="text-hospital-strong font-bold text-base m-0 mt-0.5 flex items-center gap-1.5">
                    {{ sector.nombre }}
                    <span v-if="sector.es_residentes" class="px-1.5 py-0.5 rounded text-[9px] font-bold bg-sky-950 text-sky-400 border border-sky-800">
                      Residentes
                    </span>
                  </h4>
                </div>
                <div>
                  <span v-if="sector.activo" class="inline-block px-2.5 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-950 light:bg-emerald-100 text-emerald-400 light:text-emerald-700 border border-emerald-800 light:border-emerald-300">Activo</span>
                  <span v-else class="inline-block px-2.5 py-0.5 rounded-full text-[10px] font-semibold bg-red-950 light:bg-red-100 text-red-400 light:text-red-600 border border-red-800 light:border-red-300">Inactivo</span>
                </div>
              </div>

              <p class="text-xs text-hospital-subtle m-0 line-clamp-2">
                {{ sector.descripcion || 'Sin descripción' }}
              </p>

              <div class="pt-2 border-t border-hospital-border/60 text-xs">
                <span class="text-hospital-muted block mb-1">Jefes de Servicio:</span>
                <div v-if="sector.jefes && sector.jefes.length > 0" class="flex flex-wrap gap-1">
                  <span 
                    v-for="jefe in sector.jefes" 
                    :key="jefe.user_id"
                    class="px-2 py-0.5 rounded-md bg-hospital-soft text-hospital-accent text-[11px]"
                  >
                    {{ jefe.nombre_completo }}
                  </span>
                </div>
                <span v-else class="text-hospital-muted italic">Sin jefe asignado</span>
              </div>

              <div class="flex justify-end gap-2 pt-2 border-t border-hospital-border/60" @click.stop>
                <button 
                  v-if="authStore.hasPermission('sector_show')" 
                  type="button" 
                  class="px-3 py-1 text-xs font-medium text-sky-400 light:text-sky-600 border border-sky-900/50 light:border-sky-300 rounded-lg hover:bg-sky-950/40 light:hover:bg-sky-50 cursor-pointer flex items-center gap-1" 
                  @click="openViewModal(sector)"
                >
                  <i class="bi bi-eye"></i> Ver
                </button>
                <button 
                  v-if="authStore.hasPermission('sector_update')" 
                  type="button" 
                  class="px-3 py-1 text-xs font-medium text-hospital-accent border border-hospital-border rounded-lg hover:bg-hospital-border/40 cursor-pointer flex items-center gap-1" 
                  @click="openEditModal(sector)"
                >
                  <i class="bi bi-pencil"></i> Editar
                </button>
                <button 
                  v-if="authStore.hasPermission('sector_destroy')" 
                  type="button" 
                  class="px-3 py-1 text-xs font-medium rounded-lg flex items-center gap-1 transition-all"
                  :class="sector.es_residentes 
                    ? 'text-hospital-muted border border-hospital-border/50 cursor-not-allowed opacity-50' 
                    : 'text-red-400 light:text-red-600 border border-red-900/50 light:border-red-300 hover:bg-red-950/40 light:hover:bg-red-50 cursor-pointer'"
                  :disabled="sector.es_residentes"
                  @click="!sector.es_residentes && openDeleteModal(sector)"
                >
                  <i class="bi bi-trash-fill"></i> Baja
                </button>
              </div>
            </div>
          </template>
          <template v-else>
            <div class="text-center py-6 text-hospital-muted text-sm">
              No se encontraron registros de sectores.
            </div>
          </template>
        </div>

        <!-- PAGINACIÓN Y FOOTER -->
        <footer class="bg-hospital-primary/70 py-3.5 px-5 border-t border-hospital-border flex flex-col sm:flex-row justify-between items-center gap-3">
          <div class="flex items-center gap-2">
            <label for="selectPerPage" class="text-xs text-hospital-subtle mb-0 font-medium">Mostrar:</label>
            <select 
              id="selectPerPage" 
              class="bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3 py-1.5 focus:outline-none focus:border-hospital-accent cursor-pointer transition-all" 
              v-model="sectorStore.perPage" 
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

          <nav v-if="sectorStore.totalPages > 1" class="m-0">
            <ul class="flex items-center gap-1.5 m-0 list-none">
              <li>
                <button 
                  class="page-btn px-3 py-1.5 text-xs font-medium rounded-xl bg-hospital-primary border border-hospital-border text-hospital-strong hover:bg-hospital-border/60 disabled:opacity-40 cursor-pointer transition-all active:scale-95"
                  :disabled="sectorStore.currentPage === 1"
                  @click="changePage(sectorStore.currentPage - 1)"
                >
                  <i class="bi bi-chevron-left mr-1"></i> Anterior
                </button>
              </li>
              <li v-for="page_num in sectorStore.totalPages" :key="page_num">
                <button 
                  class="page-btn px-3 py-1.5 text-xs font-bold rounded-xl border transition-all cursor-pointer active:scale-95"
                  :class="page_num === sectorStore.currentPage ? 'page-active bg-hospital-accent text-hospital-on-accent border-hospital-accent shadow-sm' : 'bg-hospital-primary border-hospital-border text-hospital-strong hover:bg-hospital-border/60'"
                  @click="changePage(page_num)"
                >
                  {{ page_num }}
                </button>
              </li>
              <li>
                <button 
                  class="page-btn px-3 py-1.5 text-xs font-medium rounded-xl bg-hospital-primary border border-hospital-border text-hospital-strong hover:bg-hospital-border/60 disabled:opacity-40 cursor-pointer transition-all active:scale-95"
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
import { sectorService } from '../../services/sectorService';

import SectorModal from './SectorModal.vue';
import SectorDetailModal from './SectorDetailModal.vue';
import SectorFilters from './SectorFilters.vue';
import ConfirmationModal from './ConfirmationModal.vue';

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

const isSectorModalOpen = ref(false);
const isDetailModalOpen = ref(false);
const modalMode = ref('create');
const selectedSector = ref(null);

const isConfirmationModalOpen = ref(false);
const confirmationTitle = ref('');
const confirmationMessage = ref('');
const confirmationIsError = ref(false);

const mouseX = ref(0);
const mouseY = ref(0);

const handleMouseMove = (e) => {
  mouseX.value = e.clientX;
  mouseY.value = e.clientY;
};

const showConfirmation = (title, message, isError = false) => {
  confirmationTitle.value = title;
  confirmationMessage.value = message;
  confirmationIsError.value = isError;
  isConfirmationModalOpen.value = true;
};

const loadData = async () => {
  const queryParams = { estado: filters.estado };
  if (filters.nombre) queryParams.nombre = filters.nombre;
  if (filters.jefe_id) queryParams.jefe_id = filters.jefe_id;

  try {
    const responseData = await sectorStore.fetchSectors(queryParams);
    if (responseData && responseData.jefes_filtro) {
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
  if (sector?.es_residentes) return;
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
.animate-fadeIn { animation: fadeIn 0.3s ease-out forwards; }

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

.btn-shine::before {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(120deg, transparent 30%, rgba(255, 255, 255, 0.45) 50%, transparent 70%);
  transform: translateX(-130%);
  transition: transform 0.7s ease;
  pointer-events: none;
}
.btn-shine:hover::before { transform: translateX(130%); }

.icon-btn {
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), background-color 0.2s, border-color 0.2s, box-shadow 0.2s;
}
.icon-btn:hover:not(:disabled) { transform: translateY(-2px) scale(1.08); }
.icon-btn:active:not(:disabled) { transform: scale(0.88); }

.row-fx td:first-child { transition: box-shadow 0.25s ease; }
.row-fx:hover td:first-child { box-shadow: inset 3px 0 0 var(--accent); }

.page-btn:hover:not(:disabled) { transform: translateY(-2px); }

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
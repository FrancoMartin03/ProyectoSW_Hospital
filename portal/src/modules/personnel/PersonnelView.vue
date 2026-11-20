<!-- src/modules/personnel/PersonnelView.vue -->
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

    <!-- CONTENIDO PRINCIPAL (z-10) -->
    <div class="relative z-10 space-y-6">
      
      <!-- ENCABEZADO -->
      <header class="anim-rise bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-2xl shadow-xl p-5 flex flex-col sm:flex-row justify-between items-sm-center gap-4 transition-all duration-300 hover:border-hospital-accent/30 hover:shadow-2xl" style="--d: 0ms">
        <div>
          <h5 class="text-xl font-bold text-hospital-strong mb-1 tracking-tight">Listado de Personal</h5>
          <p class="text-hospital-subtle text-sm m-0">Administración del personal del hospital.</p>
        </div>
        <div class="flex items-center gap-2">
          <!-- Botón Importar CSV -->
          <button 
            v-if="authStore.hasPermission('importar_personal')" 
            type="button" 
            class="btn-fx px-4 py-2 text-xs md:text-sm font-medium text-hospital-strong bg-hospital-primary border border-hospital-border rounded-xl hover:bg-hospital-border/50 hover:border-hospital-accent/50 transition-all duration-200 flex items-center gap-2 cursor-pointer shadow-sm active:scale-95" 
            @click="openImportModal"
          >
            <i class="bi bi-file-earmark-arrow-up-fill text-hospital-accent"></i> Importar Personal
          </button>
          
          <!-- Botón Nuevo Personal -->
          <button 
            v-if="authStore.hasPermission('crear_personal')" 
            type="button" 
            class="btn-fx btn-shine relative overflow-hidden px-4 py-2 text-xs md:text-sm font-semibold text-hospital-on-accent bg-hospital-accent rounded-xl hover:bg-hospital-accent-hover transition-all duration-200 flex items-center gap-2 cursor-pointer shadow-md hover:shadow-hospital-accent/30 hover:shadow-lg active:scale-95" 
            @click="openCreateModal"
          >
            <i class="bi bi-person-plus-fill"></i> Nuevo Personal
          </button>
        </div>
      </header>

      <!-- PANEL DE FILTROS Y BÚSQUEDA -->
      <PersonnelFilters 
        class="anim-rise"
        style="--d: 90ms"
        v-model:filters="filters" 
        :metadata="metadata" 
        @filter="loadData" 
        @reset="resetFilters" 
        @debounced-fetch="debouncedFetch"
      />

      <!-- LISTADO Y PAGINACIÓN -->
      <PersonnelTable
        :items="personnelStore.personnelList"
        :current-page="personnelStore.currentPage"
        :total-pages="personnelStore.totalPages"
        :per-page="personnelStore.perPage"
        :can-edit="authStore.hasPermission('editar_personal')"
        :can-delete="authStore.hasPermission('eliminar_personal')"
        @view="openViewModal"
        @edit="openEditModal"
        @delete="openDeleteModal"
        @page-change="changePage"
        @per-page-change="handlePerPageChange"
      />

    </div>

    <!-- Modales  -->
    <PersonnelModal 
      :is-open="isPersonnelModalOpen" 
      :mode="modalMode" 
      :persona-data="selectedPersona" 
      :metadata="metadata"
      @close="isPersonnelModalOpen = false"
      @save="handleSavePersonnel"
    />

    <PersonnelDetailModal 
      :is-open="isDetailModalOpen" 
      :persona="selectedPersona" 
      @close="isDetailModalOpen = false"
    />

    <!-- Modal de Importación CSV -->
    <ImportPersonnelModal 
      :is-open="isImportModalOpen" 
      @close="isImportModalOpen = false"
      @success="handleImportSuccess"
    />
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue';
import { usePersonnelStore } from '../../stores/personnelStore';
import { useAuthStore } from '../../stores/authStore';
import api from '../../services/api';
import { personnelService } from '../../services/personnelService';
import PersonnelModal from './PersonnelModal.vue';
import PersonnelDetailModal from './PersonnelDetailModal.vue';
import PersonnelFilters from './PersonnelFilters.vue';
import PersonnelTable from './PersonnelTable.vue';
import ImportPersonnelModal from './ImportPersonnelModal.vue';
import { useAvisos } from '../../stores/avisosStore';

const personnelStore = usePersonnelStore();
const authStore = useAuthStore();

const filters = reactive({
  dni: '',
  nombre: '',
  tipo_id: '',
  sector_id: '',
  tipo_menu_id: '',
  activo: true
});

const metadata = reactive({
  tipos_personal: [],
  sectores: [],
  tipos_menu: []
});

const isPersonnelModalOpen = ref(false);
const isDetailModalOpen = ref(false);
const isImportModalOpen = ref(false);
const modalMode = ref('create');
const selectedPersona = ref(null);

const avisos = useAvisos();

// Coordenadas del mouse para el spotlight interactivo
const mouseX = ref(0);
const mouseY = ref(0);

const handleMouseMove = (e) => {
  mouseX.value = e.clientX;
  mouseY.value = e.clientY;
};

const fetchMetadata = async () => {
  try {
    const response = await api.get('/personnel/metadata');
    metadata.tipos_personal = response.data.tipos_personal;
    metadata.tipos_menu = response.data.tipos_menu;
    metadata.sectores = response.data.sectores || [];
  } catch (error) {
    console.error('Error al cargar metadatos para filtros', error);
  }
};

const loadData = () => {
  const queryParams = {
    activo: filters.activo
  };
  if (filters.dni) queryParams.dni = filters.dni;
  if (filters.nombre) queryParams.nombre = filters.nombre;
  if (filters.tipo_id) queryParams.tipo_id = filters.tipo_id;
  if (filters.sector_id) queryParams.sector_id = filters.sector_id;
  if (filters.tipo_menu_id) queryParams.tipo_menu_id = filters.tipo_menu_id;

  personnelStore.fetchPersonnel(queryParams);
};

const debouncedFetch = () => {
  personnelStore.currentPage = 1;
  loadData();
};

const changePage = (page) => {
  personnelStore.setPage(page);
  loadData();
};

const handlePerPageChange = (newPerPage) => {
  personnelStore.perPage = newPerPage;
  personnelStore.currentPage = 1;
  loadData();
};

const resetFilters = () => {
  filters.dni = '';
  filters.nombre = '';
  filters.tipo_id = '';
  filters.sector_id = '';
  filters.tipo_menu_id = '';
  filters.activo = true;
  personnelStore.currentPage = 1;
  loadData();
};

const openCreateModal = () => {
  modalMode.value = 'create';
  selectedPersona.value = null;
  isPersonnelModalOpen.value = true;
};

const openEditModal = (persona) => {
  modalMode.value = 'edit';
  selectedPersona.value = persona;
  isPersonnelModalOpen.value = true;
};

const openDeleteModal = (persona) => {
  modalMode.value = 'delete';
  selectedPersona.value = persona;
  isPersonnelModalOpen.value = true;
};

const openViewModal = (persona) => {
  selectedPersona.value = persona;
  isDetailModalOpen.value = true;
};

const openImportModal = () => {
  isImportModalOpen.value = true;
};

const handleSavePersonnel = async ({ mode, data }) => {
  try {
    if (mode === 'create') {
      await personnelService.create(data);
      avisos.exito('El nuevo registro de personal se ha dado de alta con éxito.');
    } else if (mode === 'edit') {
      await personnelService.update(selectedPersona.value.dni, data);
      avisos.exito('Los datos del personal se actualizaron correctamente.');
    } else if (mode === 'delete') {
      const res = await personnelService.remove(selectedPersona.value.dni);
      avisos.exito(res.message || 'El registro ha sido procesado correctamente.');
    }
    isPersonnelModalOpen.value = false;
    loadData();
  } catch (error) {
    const errorMsg = error.response?.data?.error || 'Ocurrió un error al procesar la solicitud.';
    avisos.error(errorMsg);
  }
};

const handleImportSuccess = () => {
  loadData();
  avisos.exito('Los registros seleccionados se importaron correctamente al sistema.');
};

onMounted(() => {
  fetchMetadata(); 
  loadData();
});
</script>

<style scoped>
/* Entrada general */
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

/* Botones */
.btn-fx {
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s, background-color 0.2s, border-color 0.2s;
}
.btn-fx:hover { transform: translateY(-2px); }
.btn-fx:active { transform: translateY(0) scale(0.95); }
.btn-fx:hover i { animation: iconWiggle 0.6s ease; }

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

@keyframes iconWiggle {
  0%, 100% { transform: rotate(0) scale(1); }
  25% { transform: rotate(-14deg) scale(1.15); }
  50% { transform: rotate(10deg) scale(1.15); }
  75% { transform: rotate(-6deg) scale(1.05); }
}

/* Animaciones del fondo interactivo */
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

/* Accesibilidad */
@media (prefers-reduced-motion: reduce) {
  .anim-rise, .btn-fx:hover i { animation: none !important; }
  .btn-fx { transition: none; }
  .btn-fx:hover { transform: none; }
  .btn-shine::before { display: none; }
}
</style>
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

      <section class="anim-rise bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-2xl shadow-xl overflow-hidden" style="--d: 180ms">
        
        <!-- VISTA DE TABLA (para version de escritorio) -->
        <div class="hidden md:block overflow-x-auto">
          <table class="w-full text-left border-collapse">
            <thead>
              <tr class="bg-hospital-primary/80 text-xs uppercase tracking-wider text-hospital-accent border-b border-hospital-border">
                <th class="py-3.5 px-4 pl-6 font-bold">DNI</th>
                <th class="py-3.5 px-4 font-bold">Nombre Completo</th>
                <th class="py-3.5 px-4 font-bold">Tipo de Personal</th>
                <th class="py-3.5 px-4 font-bold">Sector</th>
                <th class="py-3.5 px-4 font-bold">Tipo de Menú</th>
                <th class="py-3.5 px-4 font-bold">Estado</th>
                <th class="py-3.5 px-4 pr-6 text-right font-bold">Acciones</th>
              </tr>
            </thead>
            <TransitionGroup tag="tbody" name="row" appear class="divide-y divide-hospital-border/40 text-sm">
              <tr 
                v-for="(persona, index) in personnelStore.personnelList" 
                :key="persona.dni" 
                :style="{ '--i': index }"
                class="row-fx hover:bg-hospital-accent/5 transition-all duration-150 cursor-pointer group"
                @click="openViewModal(persona)"
              >
                <td class="py-3.5 px-4 pl-6 font-mono font-bold text-hospital-strong group-hover:text-hospital-accent transition-colors">{{ persona.dni }}</td>
                <td class="name-cell py-3.5 px-4 font-semibold text-hospital-strong">{{ persona.nombreCompleto }}</td>
                <td class="py-3.5 px-4">
                  <span class="badge-fx inline-block px-3 py-1 rounded-full text-xs font-semibold bg-hospital-soft text-hospital-accent border border-hospital-border">
                    {{ persona.tipoPersona || '-' }}
                  </span>
                </td>
                <td class="py-3 px-4 text-hospital-subtle font-medium">{{ persona.sector }}</td>
                <td class="py-3 px-4 text-hospital-subtle font-medium">{{ persona.tipoMenu || '-' }}</td>
                <td class="py-3.5 px-4">
                  <span v-if="persona.activo" class="badge-fx inline-block px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-950/80 light:bg-emerald-100 text-emerald-400 light:text-emerald-700 border border-emerald-800 light:border-emerald-300 shadow-sm">Activo</span>
                  <span v-else class="badge-fx inline-block px-2.5 py-0.5 rounded-full text-xs font-semibold bg-red-950/80 light:bg-red-100 text-red-400 light:text-red-600 border border-red-800 light:border-red-300 shadow-sm">Inactivo</span>
                </td>
                <td class="py-3.5 px-4 pr-6 text-right" @click.stop>
                  <div class="inline-flex items-center gap-2">
                    <button 
                      v-if="authStore.hasPermission('editar_personal')" 
                      type="button" 
                      class="icon-btn icon-btn-edit p-2 text-hospital-accent bg-hospital-primary border border-hospital-border hover:bg-hospital-border rounded-xl transition-all shadow-sm cursor-pointer active:scale-90" 
                      @click="openEditModal(persona)" 
                      title="Editar"
                    >
                      <i class="bi bi-pencil text-sm"></i>
                    </button>
                    
                    <button 
                      v-if="authStore.hasPermission('eliminar_personal')" 
                      type="button" 
                      class="icon-btn icon-btn-del p-2 text-red-400 light:text-red-600 bg-hospital-primary border border-red-900/40 light:border-red-300 hover:bg-red-950/50 light:hover:bg-red-50 rounded-xl transition-all shadow-sm cursor-pointer active:scale-90" 
                      @click="openDeleteModal(persona)" 
                      title="Eliminar"
                    >
                      <i class="bi bi-trash-fill text-sm"></i>
                    </button>
                  </div>
                </td>
              </tr>

              <tr v-if="personnelStore.personnelList.length === 0" key="empty" class="empty-row">
                <td colspan="7" class="text-center py-10 text-hospital-muted italic">
                  No se encontraron registros de personal con los filtros aplicados.
                </td>
              </tr>
            </TransitionGroup>
          </table>
        </div>

        <!-- VISTA DE TARJETAS para version movil -->
        <TransitionGroup tag="div" name="card" appear class="block md:hidden p-4 space-y-3">
          <div 
            v-for="(persona, index) in personnelStore.personnelList" 
            :key="persona.dni" 
            :style="{ '--i': index }"
            class="card-fx bg-hospital-primary border border-hospital-border rounded-xl p-4 shadow-md space-y-3 relative active:border-hospital-accent transition-all"
            @click="openViewModal(persona)"
          >
            <div class="flex justify-between items-start gap-2">
              <div>
                <span class="text-xs font-mono text-hospital-accent font-bold">DNI: {{ persona.dni }}</span>
                <h4 class="text-hospital-strong font-bold text-base m-0 mt-0.5">{{ persona.nombreCompleto }}</h4>
              </div>
              <div>
                <span v-if="persona.activo" class="inline-block px-2.5 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-950 light:bg-emerald-100 text-emerald-400 light:text-emerald-700 border border-emerald-800 light:border-emerald-300">Activo</span>
                <span v-else class="inline-block px-2.5 py-0.5 rounded-full text-[10px] font-semibold bg-red-950 light:bg-red-100 text-red-400 light:text-red-600 border border-red-800 light:border-red-300">Inactivo</span>
              </div>
            </div>

            <div class="grid grid-cols-2 gap-2 text-xs pt-2 border-t border-hospital-border/60">
              <div>
                <span class="text-hospital-muted block">Tipo de Personal:</span>
                <span class="text-hospital-strong font-medium">{{ persona.tipoPersona || '-' }}</span>
              </div>
              <div>
                <span class="text-hospital-muted block">Sector:</span>
                <span class="text-hospital-strong font-medium truncate">{{ persona.sector }}</span>
              </div>
              <div class="col-span-2 pt-1">
                <span class="text-hospital-muted block">Tipo de Menú:</span>
                <span class="text-hospital-strong font-medium">{{ persona.tipoMenu || '-' }}</span>
              </div>
            </div>

            <div class="flex justify-end gap-2 pt-2 border-t border-hospital-border/60" @click.stop>
              <button 
                v-if="authStore.hasPermission('editar_personal')" 
                type="button" 
                class="icon-btn icon-btn-edit px-3 py-1 text-xs font-medium text-hospital-accent border border-hospital-border rounded-lg hover:bg-hospital-border/40 cursor-pointer flex items-center gap-1" 
                @click="openEditModal(persona)"
              >
                <i class="bi bi-pencil"></i> Editar
              </button>
              
              <button 
                v-if="authStore.hasPermission('eliminar_personal')" 
                type="button" 
                class="icon-btn icon-btn-del px-3 py-1 text-xs font-medium text-red-400 light:text-red-600 border border-red-900/50 light:border-red-300 rounded-lg hover:bg-red-950/40 light:hover:bg-red-50 cursor-pointer flex items-center gap-1" 
                @click="openDeleteModal(persona)"
              >
                <i class="bi bi-trash-fill"></i> Baja
              </button>
            </div>
          </div>

          <div v-if="personnelStore.personnelList.length === 0" key="empty" class="text-center py-6 text-hospital-muted text-sm">
            No se encontraron registros de personal.
          </div>
        </TransitionGroup>

        <!-- PAGINACIÓN Y FOOTER -->
        <footer class="bg-hospital-primary/70 py-3.5 px-5 border-t border-hospital-border flex flex-col sm:flex-row justify-between items-center gap-3">
          <div class="flex items-center gap-2">
            <label for="selectPerPage" class="text-xs text-hospital-subtle mb-0 font-medium">Mostrar:</label>
            <select 
              id="selectPerPage" 
              class="bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3 py-1.5 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/50 transition-all cursor-pointer" 
              v-model="personnelStore.perPage" 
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

          <nav v-if="personnelStore.totalPages > 1" class="m-0">
            <ul class="flex items-center gap-1.5 m-0 list-none">
              <li>
                <button 
                  class="page-btn px-3 py-1.5 text-xs font-medium rounded-xl bg-hospital-primary border border-hospital-border text-hospital-strong hover:bg-hospital-border/60 disabled:opacity-40 cursor-pointer transition-all active:scale-95"
                  :disabled="personnelStore.currentPage === 1"
                  @click="changePage(personnelStore.currentPage - 1)"
                >
                  <i class="bi bi-chevron-left mr-1"></i> Anterior
                </button>
              </li>
              <li v-for="page_num in personnelStore.totalPages" :key="page_num">
                <button 
                  class="page-btn px-3 py-1.5 text-xs font-bold rounded-xl border transition-all cursor-pointer active:scale-95"
                  :class="page_num === personnelStore.currentPage ? 'page-active bg-hospital-accent text-hospital-on-accent border-hospital-accent shadow-sm' : 'bg-hospital-primary border-hospital-border text-hospital-strong hover:bg-hospital-border/60'"
                  @click="changePage(page_num)"
                >
                  {{ page_num }}
                </button>
              </li>
              <li>
                <button 
                  class="page-btn px-3 py-1.5 text-xs font-medium rounded-xl bg-hospital-primary border border-hospital-border text-hospital-strong hover:bg-hospital-border/60 disabled:opacity-40 cursor-pointer transition-all active:scale-95"
                  :disabled="personnelStore.currentPage === personnelStore.totalPages"
                  @click="changePage(personnelStore.currentPage + 1)"
                >
                  Siguiente <i class="bi bi-chevron-right ml-1"></i>
                </button>
              </li>
            </ul>
          </nav>
        </footer>

      </section>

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

    <!-- Modal de Mensaje de Confirmación -->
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
import { usePersonnelStore } from '../../stores/personnelStore';
import { useAuthStore } from '../../stores/authStore';
import api from '../../services/api';
import { personnelService } from '../../services/personnelService';
import PersonnelModal from './PersonnelModal.vue';
import PersonnelDetailModal from './PersonnelDetailModal.vue';
import PersonnelFilters from './PersonnelFilters.vue';
import ImportPersonnelModal from './ImportPersonnelModal.vue';
import ConfirmationModal from './ConfirmationModal.vue';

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

const isConfirmationModalOpen = ref(false);
const confirmationTitle = ref('');
const confirmationMessage = ref('');
const confirmationIsError = ref(false);

// Coordenadas del mouse para el spotlight interactivo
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
      showConfirmation('¡Personal Creado!', 'El nuevo registro de personal se ha dado de alta con éxito.');
    } else if (mode === 'edit') {
      await personnelService.update(selectedPersona.value.dni, data);
      showConfirmation('¡Modificación Exitosa!', 'Los datos del personal se actualizaron correctamente.');
    } else if (mode === 'delete') {
      const res = await personnelService.remove(selectedPersona.value.dni);
      showConfirmation('¡Operación Exitosa!', res.message || 'El registro ha sido procesado correctamente.');
    }
    isPersonnelModalOpen.value = false;
    loadData();
  } catch (error) {
    const errorMsg = error.response?.data?.error || 'Ocurrió un error al procesar la solicitud.';
    showConfirmation('Error en la Operación', errorMsg, true);
  }
};

const handleImportSuccess = () => {
  loadData();
  showConfirmation('¡Importación Exitosa!', 'Los registros seleccionados se importaron correctamente al sistema.');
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

/* Botones de acción */
.icon-btn {
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), background-color 0.2s, border-color 0.2s, box-shadow 0.2s;
}
.icon-btn:hover { transform: translateY(-2px) scale(1.08); }
.icon-btn:active { transform: scale(0.88); }
.icon-btn-edit:hover { box-shadow: 0 0 0 3px color-mix(in srgb, var(--accent) 15%, transparent); }
.icon-btn-del:hover  { box-shadow: 0 0 0 3px rgba(248, 113, 113, 0.15); }
.icon-btn i { display: inline-block; }
.icon-btn-edit:hover i { animation: pencilWrite 0.6s ease; }
.icon-btn-del:hover i  { animation: shake 0.5s ease; }

@keyframes pencilWrite {
  0%, 100% { transform: rotate(0) translateX(0); }
  30% { transform: rotate(-18deg) translateX(-1px); }
  60% { transform: rotate(12deg) translateX(1px); }
}
@keyframes shake {
  0%, 100% { transform: translateX(0) rotate(0); }
  20% { transform: translateX(-2px) rotate(-10deg); }
  40% { transform: translateX(2px) rotate(10deg); }
  60% { transform: translateX(-2px) rotate(-6deg); }
  80% { transform: translateX(2px) rotate(6deg); }
}

/* Filas de la tabla */
.row-enter-active {
  animation: rowIn 0.45s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  animation-delay: calc(var(--i, 0) * 45ms);
}
.row-leave-active { display: none; }

@keyframes rowIn {
  from { opacity: 0; transform: translateX(-16px); }
  to   { opacity: 1; transform: translateX(0); }
}

.row-fx td:first-child { transition: box-shadow 0.25s ease; }
.row-fx:hover td:first-child { box-shadow: inset 3px 0 0 var(--accent); }
.row-fx .name-cell { transition: transform 0.25s ease; }
.row-fx:hover .name-cell { transform: translateX(3px); }
.row-fx:active { background-color: color-mix(in srgb, var(--accent) 10%, transparent); }

.badge-fx { transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.25s; }
.row-fx:hover .badge-fx { transform: scale(1.08); }

.empty-row { animation: rowIn 0.5s ease backwards; }

/* Tarjetas móviles */
.card-enter-active {
  animation: cardIn 0.5s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  animation-delay: calc(var(--i, 0) * 70ms);
}
.card-leave-active { display: none; }

@keyframes cardIn {
  from { opacity: 0; transform: translateY(20px) scale(0.96); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}

.card-fx { transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease; }
.card-fx:active { transform: scale(0.98); box-shadow: 0 0 0 3px color-mix(in srgb, var(--accent) 12%, transparent); }

/* Paginación */
.page-btn i { display: inline-block; transition: transform 0.2s ease; }
.page-btn:hover:not(:disabled) { transform: translateY(-2px); }
.page-btn:hover:not(:disabled) .bi-chevron-left { transform: translateX(-3px); }
.page-btn:hover:not(:disabled) .bi-chevron-right { transform: translateX(3px); }
.page-active { animation: pagePop 0.45s cubic-bezier(0.34, 1.56, 0.64, 1); }

@keyframes pagePop {
  0% { transform: scale(0.7); }
  100% { transform: scale(1); }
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
  .anim-rise, .row-enter-active, .card-enter-active, .page-active, .empty-row,
  .btn-fx:hover i, .icon-btn:hover i { animation: none !important; }
  .btn-fx, .icon-btn, .card-fx, .row-fx .name-cell { transition: none; }
  .btn-fx:hover, .icon-btn:hover, .row-fx:hover .name-cell, .page-btn:hover:not(:disabled) { transform: none; }
  .btn-shine::before { display: none; }
}
</style>
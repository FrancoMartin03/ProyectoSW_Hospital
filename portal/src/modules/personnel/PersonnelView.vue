<!-- src/views/PersonnelView.vue -->
<template>
  <div class="p-4 md:p-6 space-y-6 text-[#e2e8f0] animate-fadeIn">
    <div class="space-y-6">
      
      <!-- ENCABEZADO -->
      <header class="bg-[#0d3330] border border-[#164e4b] rounded-2xl shadow-xl p-5 flex flex-col sm:flex-row justify-between items-sm-center gap-4 transition-all duration-300 hover:border-[#3bf4c7]/30">
        <div>
          <h5 class="text-xl font-bold text-white mb-1 tracking-tight">Listado de Personal</h5>
          <p class="text-[#cbd5e1] text-sm m-0">Administración del personal del hospital, tipos, sectores y menús asignados.</p>
        </div>
        <div class="flex items-center gap-2">
          <!-- Botón Importar CSV -->
          <button 
            v-if="authStore.hasPermission('importar_personal')" 
            type="button" 
            class="px-4 py-2 text-xs md:text-sm font-medium text-white bg-[#051614] border border-[#164e4b] rounded-xl hover:bg-[#164e4b]/50 hover:border-[#3bf4c7]/50 transition-all duration-200 flex items-center gap-2 cursor-pointer shadow-sm active:scale-95" 
            @click="openImportModal"
          >
            <i class="bi bi-file-earmark-arrow-up-fill text-[#3bf4c7]"></i> Importar Personal
          </button>
          
          <!-- Botón Nuevo Personal -->
          <button 
            v-if="authStore.hasPermission('crear_personal')" 
            type="button" 
            class="px-4 py-2 text-xs md:text-sm font-semibold text-[#051614] bg-[#3bf4c7] rounded-xl hover:bg-[#22d3a7] transition-all duration-200 flex items-center gap-2 cursor-pointer shadow-md hover:shadow-[#3bf4c7]/20 active:scale-95" 
            @click="openCreateModal"
          >
            <i class="bi bi-person-plus-fill"></i> Nuevo Personal
          </button>
        </div>
      </header>

      <!-- PANEL DE FILTROS Y BÚSQUEDA (COLAPSABLE) -->
      <section class="bg-[#0d3330] border border-[#164e4b] rounded-2xl shadow-xl overflow-hidden transition-all duration-300">
        
        <!-- Header del Panel de Filtros con botón para colapsar -->
        <div class="bg-[#051614]/60 border-b border-[#164e4b] py-3 px-5 flex justify-between items-center">
          <span class="text-xs font-bold uppercase tracking-wider text-[#3bf4c7] flex items-center gap-2">
            <i class="bi bi-funnel-fill"></i> Panel de Filtros y Búsqueda
          </span>
          <button 
            type="button" 
            class="text-gray-400 hover:text-white transition-colors p-1 cursor-pointer focus:outline-none" 
            @click="isFiltersOpen = !isFiltersOpen"
            :aria-expanded="isFiltersOpen"
          >
            <i class="bi bi-chevron-down transform transition-transform duration-300" :class="{ 'rotate-180': !isFiltersOpen }"></i>
          </button>
        </div>
        
        <!-- Contenido Colapsable -->
        <div v-show="isFiltersOpen" class="p-5 transition-all duration-300">
          <div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-12 gap-4 items-end">
            
            <!-- DNI -->
            <div class="lg:col-span-2">
              <label for="dni" class="block text-xs font-bold text-gray-300 mb-1.5">DNI</label>
              <input 
                type="text" 
                id="dni" 
                v-model="filters.dni" 
                @input="debouncedFetch" 
                placeholder="Ej: 35123456"
                class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs md:text-sm rounded-xl px-3 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 placeholder:text-gray-500 transition-all"
              >
            </div>

            <!-- Nombre / Apellido -->
            <div class="lg:col-span-3">
              <label for="nombre" class="block text-xs font-bold text-gray-300 mb-1.5">Nombre / Apellido</label>
              <input 
                type="text" 
                id="nombre" 
                v-model="filters.nombre" 
                @input="debouncedFetch" 
                placeholder="Ej: Juan Pérez"
                class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs md:text-sm rounded-xl px-3 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 placeholder:text-gray-500 transition-all"
              >
            </div>

            <!-- Tipo de Personal -->
            <div class="lg:col-span-2">
              <label for="tipo_id" class="block text-xs font-bold text-gray-300 mb-1.5">Tipo de Personal</label>
              <select 
                id="tipo_id" 
                v-model="filters.tipo_id" 
                @change="loadData"
                class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs md:text-sm rounded-xl px-3 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 transition-all cursor-pointer"
              >
                <option value="">Todos</option>
                <option v-for="tp in metadata.tipos_personal" :key="tp.id" :value="tp.id">{{ tp.nombre }}</option>
              </select>
            </div>

            <!-- Sector -->
            <div class="lg:col-span-2">
              <label for="sector_id" class="block text-xs font-bold text-gray-300 mb-1.5">Sector</label>
              <select 
                id="sector_id" 
                v-model="filters.sector_id" 
                @change="loadData"
                class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs md:text-sm rounded-xl px-3 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 transition-all cursor-pointer"
              >
                <option value="">Todos</option>
                <option v-for="sec in metadata.sectores" :key="sec.id" :value="sec.id">{{ sec.nombre }}</option>
              </select>
            </div>

            <!-- Tipo de Menú (NUEVO) -->
            <div class="lg:col-span-2">
              <label for="tipo_menu_id" class="block text-xs font-bold text-gray-300 mb-1.5">Tipo de Menú</label>
              <select 
                id="tipo_menu_id" 
                v-model="filters.tipo_menu_id" 
                @change="loadData"
                class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs md:text-sm rounded-xl px-3 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 transition-all cursor-pointer"
              >
                <option value="">Todos</option>
                <option v-for="tm in metadata.tipos_menu" :key="tm.id" :value="tm.id">{{ tm.nombre }}</option>
              </select>
            </div>

            <!-- Estado -->
            <div class="lg:col-span-1">
              <label for="activo" class="block text-xs font-bold text-gray-300 mb-1.5">Estado</label>
              <select 
                id="activo" 
                v-model="filters.activo" 
                @change="loadData"
                class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs md:text-sm rounded-xl px-3 py-2.5 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 transition-all cursor-pointer"
              >
                <option :value="true">Activo</option>
                <option :value="false">Inactivo</option>
              </select>
            </div>

            <!-- Botones de Acción -->
            <div class="lg:col-span-12 flex justify-end gap-3 pt-3 border-t border-[#164e4b]/40 mt-1">
              <button 
                type="button" 
                class="px-4 py-2 text-xs font-medium text-gray-300 bg-[#051614] border border-[#164e4b] rounded-xl hover:bg-[#164e4b]/40 hover:text-white transition-all cursor-pointer flex items-center gap-1.5 active:scale-95" 
                @click="resetFilters"
              >
                <i class="bi bi-x-circle"></i> Limpiar
              </button>
              <button 
                type="button" 
                class="px-5 py-2 text-xs font-semibold text-[#051614] bg-[#3bf4c7] rounded-xl hover:bg-[#22d3a7] transition-all cursor-pointer flex items-center gap-1.5 shadow-md active:scale-95" 
                @click="loadData"
              >
                <i class="bi bi-search"></i> Filtrar
              </button>
            </div>

          </div>
        </div>
      </section>

      <!-- RESULTADOS (TABLA / TARJETAS) -->
      <section class="bg-[#0d3330] border border-[#164e4b] rounded-2xl shadow-xl overflow-hidden">
        
        <!-- VISTA DE TABLA (Escritorio / md en adelante) -->
        <div class="hidden md:block overflow-x-auto">
          <table class="w-full text-left border-collapse">
            <thead>
              <tr class="bg-[#051614]/80 text-xs uppercase tracking-wider text-[#3bf4c7] border-b border-[#164e4b]">
                <th class="py-3.5 px-4 pl-6 font-bold">DNI</th>
                <th class="py-3.5 px-4 font-bold">Nombre Completo</th>
                <th class="py-3.5 px-4 font-bold">Tipo de Personal</th>
                <th class="py-3.5 px-4 font-bold">Sector</th>
                <th class="py-3.5 px-4 font-bold">Tipo de Menú</th>
                <th class="py-3.5 px-4 font-bold">Estado</th>
                <th class="py-3.5 px-4 pr-6 text-right font-bold">Acciones</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-[#164e4b]/40 text-sm">
              <template v-if="personnelStore.personnelList.length > 0">
                <tr 
                  v-for="persona in personnelStore.personnelList" 
                  :key="persona.dni" 
                  class="hover:bg-[#3bf4c7]/5 transition-all duration-150 cursor-pointer group"
                  @click="openViewModal(persona)"
                >
                  <td class="py-3.5 px-4 pl-6 font-mono font-bold text-white group-hover:text-[#3bf4c7] transition-colors">{{ persona.dni }}</td>
                  <td class="py-3.5 px-4 font-semibold text-white">{{ persona.nombreCompleto }}</td>
                  <td class="py-3.5 px-4">
                    <span class="inline-block px-3 py-1 rounded-full text-xs font-semibold bg-[#134642] text-[#3bf4c7] border border-[#164e4b]">
                      {{ persona.tipoPersona || '-' }}
                    </span>
                  </td>
                  <td class="py-3 px-4 text-[#cbd5e1] font-medium">{{ persona.sector }}</td>
                  <td class="py-3 px-4 text-[#cbd5e1] font-medium">{{ persona.tipoMenu || '-' }}</td>
                  <td class="py-3.5 px-4">
                    <span v-if="persona.activo" class="inline-block px-2.5 py-0.5 rounded-full text-xs font-semibold bg-emerald-950/80 text-emerald-400 border border-emerald-800 shadow-sm">Activo</span>
                    <span v-else class="inline-block px-2.5 py-0.5 rounded-full text-xs font-semibold bg-red-950/80 text-red-400 border border-red-800 shadow-sm">Inactivo</span>
                  </td>
                  <td class="py-3.5 px-4 pr-6 text-right" @click.stop>
                    <div class="inline-flex items-center gap-2">
                      <button 
                        v-if="authStore.hasPermission('editar_personal')" 
                        type="button" 
                        class="p-2 text-[#3bf4c7] bg-[#051614] border border-[#164e4b] hover:bg-[#164e4b] rounded-xl transition-all shadow-sm cursor-pointer active:scale-90" 
                        @click="openEditModal(persona)" 
                        title="Editar"
                      >
                        <i class="bi bi-pencil text-sm"></i>
                      </button>
                      
                      <button 
                        v-if="authStore.hasPermission('eliminar_personal')" 
                        type="button" 
                        class="p-2 text-red-400 bg-[#051614] border border-red-900/40 hover:bg-red-950/50 rounded-xl transition-all shadow-sm cursor-pointer active:scale-90" 
                        @click="openDeleteModal(persona)" 
                        title="Eliminar"
                      >
                        <i class="bi bi-trash-fill text-sm"></i>
                      </button>
                    </div>
                  </td>
                </tr>
              </template>
              <template v-else>
                <tr>
                  <td colspan="7" class="text-center py-10 text-gray-400 italic">
                    No se encontraron registros de personal con los filtros aplicados.
                  </td>
                </tr>
              </template>
            </tbody>
          </table>
        </div>

        <!-- VISTA DE TARJETAS (Celular / menor a md) -->
        <div class="block md:hidden p-4 space-y-3">
          <template v-if="personnelStore.personnelList.length > 0">
            <div 
              v-for="persona in personnelStore.personnelList" 
              :key="persona.dni" 
              class="bg-[#051614] border border-[#164e4b] rounded-xl p-4 shadow-md space-y-3 relative active:border-[#3bf4c7] transition-all"
              @click="openViewModal(persona)"
            >
              <div class="flex justify-between items-start gap-2">
                <div>
                  <span class="text-xs font-mono text-[#3bf4c7] font-bold">DNI: {{ persona.dni }}</span>
                  <h4 class="text-white font-bold text-base m-0 mt-0.5">{{ persona.nombreCompleto }}</h4>
                </div>
                <div>
                  <span v-if="persona.activo" class="inline-block px-2.5 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-950 text-emerald-400 border border-emerald-800">Activo</span>
                  <span v-else class="inline-block px-2.5 py-0.5 rounded-full text-[10px] font-semibold bg-red-950 text-red-400 border border-red-800">Inactivo</span>
                </div>
              </div>

              <div class="grid grid-cols-2 gap-2 text-xs pt-2 border-t border-[#164e4b]/60">
                <div>
                  <span class="text-[#94a3b8] block">Tipo de Personal:</span>
                  <span class="text-white font-medium">{{ persona.tipoPersona || '-' }}</span>
                </div>
                <div>
                  <span class="text-[#94a3b8] block">Sector:</span>
                  <span class="text-white font-medium truncate">{{ persona.sector }}</span>
                </div>
                <div class="col-span-2 pt-1">
                  <span class="text-[#94a3b8] block">Tipo de Menú:</span>
                  <span class="text-white font-medium">{{ persona.tipoMenu || '-' }}</span>
                </div>
              </div>

              <div class="flex justify-end gap-2 pt-2 border-t border-[#164e4b]/60" @click.stop>
                <button 
                  v-if="authStore.hasPermission('editar_personal')" 
                  type="button" 
                  class="px-3 py-1 text-xs font-medium text-[#3bf4c7] border border-[#164e4b] rounded-lg hover:bg-[#164e4b]/40 cursor-pointer flex items-center gap-1" 
                  @click="openEditModal(persona)"
                >
                  <i class="bi bi-pencil"></i> Editar
                </button>
                
                <button 
                  v-if="authStore.hasPermission('eliminar_personal')" 
                  type="button" 
                  class="px-3 py-1 text-xs font-medium text-red-400 border border-red-900/50 rounded-lg hover:bg-red-950/40 cursor-pointer flex items-center gap-1" 
                  @click="openDeleteModal(persona)"
                >
                  <i class="bi bi-trash-fill"></i> Baja
                </button>
              </div>
            </div>
          </template>
          <template v-else>
            <div class="text-center py-6 text-gray-400 text-sm">
              No se encontraron registros de personal.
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
              v-model="personnelStore.perPage" 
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

          <nav v-if="personnelStore.totalPages > 1" class="m-0">
            <ul class="flex items-center gap-1.5 m-0 list-none">
              <li>
                <button 
                  class="px-3 py-1.5 text-xs font-medium rounded-xl bg-[#051614] border border-[#164e4b] text-white hover:bg-[#164e4b]/60 disabled:opacity-40 cursor-pointer transition-all active:scale-95"
                  :disabled="personnelStore.currentPage === 1"
                  @click="changePage(personnelStore.currentPage - 1)"
                >
                  <i class="bi bi-chevron-left mr-1"></i> Anterior
                </button>
              </li>
              <li v-for="page_num in personnelStore.totalPages" :key="page_num">
                <button 
                  class="px-3 py-1.5 text-xs font-bold rounded-xl border transition-all cursor-pointer active:scale-95"
                  :class="page_num === personnelStore.currentPage ? 'bg-[#3bf4c7] text-[#051614] border-[#3bf4c7] shadow-sm' : 'bg-[#051614] border-[#164e4b] text-white hover:bg-[#164e4b]/60'"
                  @click="changePage(page_num)"
                >
                  {{ page_num }}
                </button>
              </li>
              <li>
                <button 
                  class="px-3 py-1.5 text-xs font-medium rounded-xl bg-[#051614] border border-[#164e4b] text-white hover:bg-[#164e4b]/60 disabled:opacity-40 cursor-pointer transition-all active:scale-95"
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
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue';
import { usePersonnelStore } from '../../stores/personnelStore';
import { useAuthStore } from '../../stores/authStore';

const personnelStore = usePersonnelStore();
const authStore = useAuthStore();

// Estado para colapsar o expandir el panel de filtros
const isFiltersOpen = ref(true);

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

let timeoutId = null;
const debouncedFetch = () => {
  clearTimeout(timeoutId);
  timeoutId = setTimeout(() => {
    personnelStore.currentPage = 1;
    loadData();
  }, 300);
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

const openCreateModal = () => {};
const openEditModal = (persona) => {};
const openDeleteModal = (persona) => {};
const openViewModal = (persona) => {};
const openImportModal = () => {};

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
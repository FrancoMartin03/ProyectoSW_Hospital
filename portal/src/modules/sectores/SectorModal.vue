<!-- src/modules/sectors/SectorModal.vue -->
<template>
  <Teleport to="body">
    <Transition name="modal-fade">
      <div v-if="isOpen" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md overflow-y-auto">
        
        <!-- Contenedor del Modal -->
        <div class="bg-[#0d3330] border border-[#164e4b] rounded-3xl shadow-2xl w-full max-w-2xl overflow-hidden text-[#e2e8f0] transform transition-all my-8">
          
          <!-- Encabezado -->
          <header class="py-5 px-8 border-b border-[#164e4b] flex justify-between items-center" :class="mode === 'delete' ? 'bg-[#3b0d0d]/80' : 'bg-[#071f1d]'">
            <div class="flex items-center gap-3">
              <div class="w-10 h-10 rounded-2xl flex items-center justify-center shadow-inner" :class="mode === 'delete' ? 'bg-red-900/50 text-red-400' : 'bg-[#134642] text-[#3bf4c7]'">
                <i :class="[headerIcon, 'text-lg']"></i>
              </div>
              <div>
                <h3 class="text-white font-bold text-lg tracking-tight m-0">{{ modalTitle }}</h3>
                <p class="text-xs text-gray-300 m-0">Complete la información del sector requerida en el sistema</p>
              </div>
            </div>
            <button type="button" class="w-9 h-9 rounded-xl bg-[#051614] border border-[#164e4b] text-gray-400 hover:text-white hover:border-[#3bf4c7] transition-all flex items-center justify-center cursor-pointer" @click="close">
              <i class="bi bi-x-lg"></i>
            </button>
          </header>

          <form @submit.prevent="handleSubmit">
            <div class="p-8 space-y-6 max-h-[75vh] overflow-y-auto custom-scrollbar">
              
              <!-- Mensaje para Baja / Eliminación -->
              <div v-if="mode === 'delete'" class="bg-red-950/50 border border-red-900/60 p-5 rounded-2xl flex items-start gap-4 text-red-200 text-sm">
                <i class="bi bi-exclamation-triangle-fill text-red-400 text-xl shrink-0 mt-0.5"></i>
                <div class="space-y-1">
                  <span class="font-bold text-white block">Atención sobre la baja del sector</span>
                  <p class="m-0 text-red-300">{{ deleteMessage }}</p>
                </div>
              </div>

              <!-- Campos del Formulario (Crear / Editar) -->
              <div v-else class="grid grid-cols-1 gap-5">
                
                <!-- Nombre del Sector -->
                <div class="space-y-1.5">
                  <label for="nombre" class="block text-xs font-bold uppercase tracking-wider text-gray-300">
                    Nombre del Sector <span class="text-[#3bf4c7]">*</span>
                  </label>
                  <input 
                    type="text" 
                    id="nombre" 
                    v-model="form.nombre" 
                    placeholder="Ej: Quirófano, Guardia..."
                    required
                    class="w-full bg-[#051614] border border-[#164e4b] text-white text-sm rounded-2xl px-4 py-3 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 transition-all placeholder:text-gray-600 shadow-inner"
                  >
                </div>

                <!-- Descripción del Sector -->
                <div class="space-y-1.5">
                  <label for="descripcion" class="block text-xs font-bold uppercase tracking-wider text-gray-300">
                    Descripción
                  </label>
                  <textarea 
                    id="descripcion" 
                    v-model="form.descripcion" 
                    rows="3"
                    placeholder="Ingrese una descripción detallada de la ubicación o función del sector..."
                    class="w-full bg-[#051614] border border-[#164e4b] text-white text-sm rounded-2xl px-4 py-3 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 transition-all placeholder:text-gray-600 shadow-inner resize-none"
                  ></textarea>
                </div>

                <!-- Selección de Jefes de Servicio -->
                <div class="space-y-1.5">
                  <label for="jefes_ids" class="block text-xs font-bold uppercase tracking-wider text-gray-300">
                    Jefes de Servicio Asignados
                  </label>
                  
                  <div v-if="loadingJefes" class="flex items-center gap-2 py-2 text-xs text-[#3bf4c7]">
                    <div class="w-4 h-4 border-2 border-[#3bf4c7] border-t-transparent rounded-full animate-spin"></div>
                    <span>Cargando usuarios disponibles...</span>
                  </div>

                  <select 
                    v-else
                    id="jefes_ids" 
                    v-model="form.jefes_ids" 
                    multiple
                    class="w-full bg-[#051614] border border-[#164e4b] text-white text-sm rounded-2xl px-4 py-3 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 transition-all cursor-pointer min-h-[110px] custom-scrollbar shadow-inner"
                  >
                    <option 
                      v-for="jefe in jefesDisponibles" 
                      :key="jefe.user_id" 
                      :value="jefe.user_id"
                      class="py-1.5 px-2 rounded hover:bg-[#164e4b]"
                    >
                      {{ jefe.nombre_completo }}
                    </option>
                  </select>
                  <span class="text-gray-400 text-[11px] block pl-1">
                    Mantenga presionada la tecla <kbd class="px-1.5 py-0.5 bg-[#051614] border border-[#164e4b] rounded text-gray-300 font-mono">Ctrl</kbd> (o <kbd class="px-1.5 py-0.5 bg-[#051614] border border-[#164e4b] rounded text-gray-300 font-mono">Cmd</kbd> en Mac) para seleccionar varios jefes.
                  </span>
                </div>

              </div>

            </div>

            <!-- Pie del Modal -->
            <footer class="py-4 px-8 bg-[#071f1d] border-t border-[#164e4b] flex justify-end gap-3">
              <button type="button" class="px-6 py-2.5 text-sm font-medium text-gray-300 bg-transparent border border-[#164e4b] rounded-xl hover:bg-[#164e4b]/40 hover:text-white transition-all cursor-pointer active:scale-95" @click="close">
                Cancelar
              </button>
              <button 
                type="submit" 
                class="px-7 py-2.5 text-sm font-bold rounded-xl transition-all cursor-pointer shadow-lg active:scale-95 flex items-center gap-2"
                :class="mode === 'delete' ? 'bg-red-600 text-white hover:bg-red-700 shadow-red-900/30' : 'bg-[#3bf4c7] text-[#051614] hover:bg-[#22d3a7] shadow-[#3bf4c7]/20'"
              >
                <i :class="mode === 'delete' ? 'bi bi-trash-fill' : 'bi bi-check-lg'"></i>
                {{ submitButtonText }}
              </button>
            </footer>
          </form>
        </div>

      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { ref, reactive, computed, watch } from 'vue';
import api from '../../services/api';

const props = defineProps({
  isOpen: Boolean,
  mode: { type: String, default: 'create' }, 
  sectorData: { type: Object, default: null },
  metadata: { type: Object, default: () => ({ jefes_filtro: [] }) }
});

const emit = defineEmits(['close', 'save']);

const form = reactive({
  nombre: '',
  descripcion: '',
  jefes_ids: []
});

const jefesDisponibles = ref([]);
const loadingJefes = ref(false);

// Cargar jefes candidatos al editar (usando GET /api/sectors/<id>) o usar los del filtro en crear
const loadJefesData = async () => {
  if (props.mode === 'edit' && props.sectorData?.sector_id) {
    loadingJefes.value = true;
    try {
      const response = await api.get(`/api/sectors/${props.sectorData.sector_id}`);
      //  Usa los nombres devueltos por api_sectors.py
      jefesDisponibles.value = response.data.jefes_disponibles || [];
      form.jefes_ids = response.data.selected_jefes || [];
    } catch (error) {
      console.error('Error al obtener jefes disponibles para edición', error);
      jefesDisponibles.value = props.metadata.jefes_filtro || [];
    } finally {
      loadingJefes.value = false;
    }
  } else {
    // Modo creación: usar los jefes recibidos en la metadata inicial
    jefesDisponibles.value = props.metadata.jefes_filtro || [];
  }
};

watch(() => props.isOpen, (val) => {
  if (val) {
    if (props.sectorData && (props.mode === 'edit' || props.mode === 'delete')) {
      form.nombre = props.sectorData.nombre || '';
      form.descripcion = props.sectorData.descripcion || '';
      form.jefes_ids = props.sectorData.jefes ? props.sectorData.jefes.map(j => j.user_id) : [];
      loadJefesData();
    } else if (props.mode === 'create') {
      form.nombre = '';
      form.descripcion = '';
      form.jefes_ids = [];
      loadJefesData();
    }
  }
}, { immediate: true });

const modalTitle = computed(() => {
  if (props.mode === 'create') return 'Registrar Nuevo Sector';
  if (props.mode === 'edit') return 'Modificar Datos del Sector';
  return 'Confirmar Baja del Sector';
});

const headerIcon = computed(() => {
  if (props.mode === 'create') return 'bi bi-[#3bf4c7] bi-hospital';
  if (props.mode === 'edit') return 'bi bi-pencil-square';
  return 'bi bi-trash-fill';
});

const submitButtonText = computed(() => {
  if (props.mode === 'create') return 'Registrar Sector';
  if (props.mode === 'edit') return 'Guardar Cambios';
  return 'Sí, Proceder con la Baja';
});

const deleteMessage = computed(() => {
  return `Está a punto de dar de baja al sector "${props.sectorData?.nombre || ''}". El sistema evaluará dependencias automáticas (si posee registros históricos o raciones asignadas pasará a estado inactivo, de lo contrario se eliminará definitivamente).`;
});

const close = () => {
  emit('close');
};

const handleSubmit = () => {
  emit('save', { 
    mode: props.mode, 
    data: { 
      nombre: form.nombre,
      descripcion: form.descripcion,
      jefes_ids: form.jefes_ids
    } 
  });
};
</script>

<style scoped>
.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.25s ease;
}
.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}

.custom-scrollbar::-webkit-scrollbar {
  width: 6px;
}
.custom-scrollbar::-webkit-scrollbar-track {
  background: #051614;
  border-radius: 8px;
}
.custom-scrollbar::-webkit-scrollbar-thumb {
  background: #164e4b;
  border-radius: 8px;
}
.custom-scrollbar::-webkit-scrollbar-thumb:hover {
  background: #3bf4c7;
}
</style>
<!-- src/modules/sectors/SectorModal.vue -->
<template>
  <Teleport to="body">
    <Transition name="modal-fade" :duration="{ enter: 500, leave: 250 }">
      <div v-if="isOpen" class="fixed inset-0 z-50 flex items-center justify-center p-4 modal-overlay backdrop-blur-md overflow-y-auto">
        
        <!-- Contenedor del Modal -->
        <div class="modal-panel bg-hospital-secondary border border-hospital-border rounded-3xl shadow-2xl w-full max-w-2xl overflow-hidden text-hospital-text transform transition-all my-8">
          
          <!-- Encabezado -->
          <header class="py-5 px-8 border-b border-hospital-border flex justify-between items-center transition-colors duration-300" :class="mode === 'delete' ? 'bg-red-950/80 light:bg-red-100' : 'bg-hospital-bar'">
            <div class="flex items-center gap-3">
              <div class="hdr-icon w-10 h-10 rounded-2xl flex items-center justify-center shadow-inner" :class="mode === 'delete' ? 'bg-red-900/50 light:bg-red-100 text-red-400 light:text-red-600' : 'bg-hospital-soft text-hospital-accent'">
                <i :class="[headerIcon, 'text-lg']"></i>
              </div>
              <div>
                <h3 class="text-hospital-strong font-bold text-lg tracking-tight m-0">{{ modalTitle }}</h3>
                <p class="text-xs text-hospital-subtle m-0">Complete la información del sector requerida en el sistema</p>
              </div>
            </div>
            <button type="button" class="close-btn w-9 h-9 rounded-xl bg-hospital-primary border border-hospital-border text-hospital-muted hover:text-hospital-strong hover:border-hospital-accent transition-all flex items-center justify-center cursor-pointer" @click="close">
              <i class="bi bi-x-lg"></i>
            </button>
          </header>

          <form @submit.prevent="handleSubmit">
            <div class="p-8 space-y-6 max-h-[75vh] overflow-y-auto custom-scrollbar">
              
              <!-- Mensaje para Baja / Eliminación -->
              <div v-if="mode === 'delete'" class="warn-box bg-red-950/50 light:bg-red-100 border border-red-900/60 light:border-red-300 p-5 rounded-2xl flex items-start gap-4 text-red-200 light:text-red-900 text-sm">
                <i class="warn-icon bi bi-exclamation-triangle-fill text-red-400 light:text-red-600 text-xl shrink-0 mt-0.5"></i>
                <div class="space-y-1">
                  <span class="font-bold text-hospital-strong block">Atención sobre la baja del sector</span>
                  <p v-if="sectorData?.es_residentes" class="m-0 text-red-300 font-bold">
                    El sector de Residentes es un sector del sistema y no se puede desactivar ni eliminar.
                  </p>
                  <p v-else class="m-0 text-red-300 light:text-red-700">{{ deleteMessage }}</p>
                </div>
              </div>

              <!-- Campos del Formulario (Crear / Editar) -->
              <div v-else class="stagger-in grid grid-cols-1 gap-5">
                
                <!-- Nombre del Sector -->
                <div class="field space-y-1.5">
                  <label for="nombre" class="block text-xs font-bold uppercase tracking-wider text-hospital-subtle">
                    Nombre del Sector <span class="text-hospital-accent">*</span>
                  </label>
                  <input 
                    type="text" 
                    id="nombre" 
                    v-model="form.nombre" 
                    placeholder="Ej: Quirófano, Guardia..."
                    required
                    class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-sm rounded-2xl px-4 py-3 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all placeholder:text-hospital-muted/50 shadow-inner"
                  >
                </div>

                <!-- Descripción del Sector -->
                <div class="field space-y-1.5">
                  <label for="descripcion" class="block text-xs font-bold uppercase tracking-wider text-hospital-subtle">
                    Descripción
                  </label>
                  <textarea 
                    id="descripcion" 
                    v-model="form.descripcion" 
                    rows="3"
                    placeholder="Ingrese una descripción detallada de la ubicación o función del sector..."
                    class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-sm rounded-2xl px-4 py-3 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all placeholder:text-hospital-muted/50 shadow-inner resize-none"
                  ></textarea>
                </div>

                <!-- Switch Sector de Residentes -->
                <div class="field space-y-1.5 bg-hospital-primary/50 border border-hospital-border/60 p-4 rounded-2xl">
                  <label class="flex items-center justify-between cursor-pointer select-none">
                    <span class="text-xs font-bold uppercase tracking-wider text-hospital-subtle flex items-center gap-2">
                      <i class="bi bi-mortarboard text-hospital-accent"></i> ¿Es Sector de Residentes?
                    </span>
                    <input 
                      type="checkbox" 
                      v-model="form.es_residentes" 
                      class="w-4 h-4 rounded border-hospital-border text-hospital-accent focus:ring-hospital-accent bg-hospital-primary cursor-pointer"
                    >
                  </label>
                  <p class="text-[11px] text-hospital-muted m-0 pt-1">
                    Marque esta casilla únicamente si corresponde al sector de Residentes. Recuerde que solo puede existir un único sector de residentes en el sistema.
                  </p>
                </div>

                <!-- Selección de Jefes de Servicio -->
                <div class="field space-y-1.5">
                  <label for="jefes_ids" class="block text-xs font-bold uppercase tracking-wider text-hospital-subtle">
                    Jefes de Servicio Asignados
                  </label>
                  
                  <div v-if="loadingJefes" class="flex items-center gap-2 py-2 text-xs text-hospital-accent">
                    <div class="w-4 h-4 border-2 border-hospital-accent border-t-transparent rounded-full animate-spin"></div>
                    <span>Cargando usuarios disponibles...</span>
                  </div>

                  <select 
                    v-else
                    id="jefes_ids" 
                    v-model="form.jefes_ids" 
                    multiple
                    class="w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-sm rounded-2xl px-4 py-3 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all cursor-pointer min-h-[110px] custom-scrollbar shadow-inner"
                  >
                    <option 
                      v-for="jefe in jefesDisponibles" 
                      :key="jefe.user_id" 
                      :value="jefe.user_id"
                      class="py-1.5 px-2 rounded bg-hospital-primary hover:bg-hospital-soft"
                    >
                      {{ jefe.nombre_completo }}
                    </option>
                  </select>
                  <span class="text-hospital-muted text-[11px] block pl-1">
                    Mantenga presionada la tecla <kbd class="px-1.5 py-0.5 bg-hospital-primary border border-hospital-border rounded text-hospital-strong font-mono">Ctrl</kbd> (o <kbd class="px-1.5 py-0.5 bg-hospital-primary border border-hospital-border rounded text-hospital-strong font-mono">Cmd</kbd> en Mac) para seleccionar varios jefes.
                  </span>
                </div>

              </div>

            </div>

            <!-- Pie del Modal -->
            <footer class="py-4 px-8 bg-hospital-bar border-t border-hospital-border flex justify-end gap-3">
              <button type="button" class="btn-fx px-6 py-2.5 text-sm font-medium text-hospital-subtle bg-transparent border border-hospital-border rounded-xl hover:bg-hospital-border/40 hover:text-hospital-strong transition-all cursor-pointer active:scale-95" @click="close">
                Cancelar
              </button>
              <button 
                type="submit" 
                class="btn-fx btn-submit relative overflow-hidden px-7 py-2.5 text-sm font-bold rounded-xl transition-all cursor-pointer shadow-lg active:scale-95 flex items-center gap-2"
                :class="mode === 'delete' ? 'btn-danger bg-red-600 text-white hover:bg-red-700 shadow-red-900/30' : 'btn-shine bg-hospital-accent text-hospital-on-accent hover:bg-hospital-accent-hover shadow-hospital-accent/20 hover:shadow-hospital-accent/40'"
                :disabled="mode === 'delete' && sectorData?.es_residentes"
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
import { ref, reactive, computed, watch, onMounted, onBeforeUnmount } from 'vue';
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
  es_residentes: false,
  jefes_ids: []
});

const jefesDisponibles = ref([]);
const loadingJefes = ref(false);

const loadJefesData = async () => {
  if (props.mode === 'edit' && props.sectorData?.sector_id) {
    loadingJefes.value = true;
    try {
      const response = await api.get(`/sectors/${props.sectorData.sector_id}`);
      jefesDisponibles.value = response.data.jefes_disponibles || [];
      form.jefes_ids = response.data.selected_jefes || [];
    } catch (error) {
      console.error('Error al obtener jefes disponibles para edición', error);
      jefesDisponibles.value = props.metadata.jefes_filtro || [];
    } finally {
      loadingJefes.value = false;
    }
  } else {
    jefesDisponibles.value = props.metadata.jefes_filtro || [];
  }
};

watch(() => props.isOpen, (val) => {
  if (val) {
    if (props.sectorData && (props.mode === 'edit' || props.mode === 'delete')) {
      form.nombre = props.sectorData.nombre || '';
      form.descripcion = props.sectorData.descripcion || '';
      form.es_residentes = !!props.sectorData.es_residentes;
      form.jefes_ids = props.sectorData.jefes ? props.sectorData.jefes.map(j => j.user_id) : [];
      loadJefesData();
    } else if (props.mode === 'create') {
      form.nombre = '';
      form.descripcion = '';
      form.es_residentes = false;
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
  if (props.mode === 'create') return 'bi bi-hospital-fill';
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
      es_residentes: form.es_residentes,
      jefes_ids: form.jefes_ids
    } 
  });
};

const onKeydown = (e) => {
  if (e.key === 'Escape' && props.isOpen) close();
};
onMounted(() => window.addEventListener('keydown', onKeydown));
onBeforeUnmount(() => window.removeEventListener('keydown', onKeydown));
</script>

<style scoped>
.modal-overlay { background: var(--overlay); }

.modal-fade-enter-active, .modal-fade-leave-active { transition: opacity 0.25s ease; }
.modal-fade-enter-from, .modal-fade-leave-to { opacity: 0; }
.modal-fade-enter-active .modal-panel { transition: transform 0.5s cubic-bezier(0.34, 1.56, 0.64, 1), opacity 0.3s ease; }
.modal-fade-leave-active .modal-panel { transition: transform 0.22s ease-in, opacity 0.2s ease; }
.modal-fade-enter-from .modal-panel { transform: translateY(32px) scale(0.92); opacity: 0; }
.modal-fade-leave-to .modal-panel { transform: translateY(16px) scale(0.96); opacity: 0; }

.hdr-icon { animation: iconSpring 0.7s 0.15s cubic-bezier(0.34, 1.56, 0.64, 1) backwards; }
@keyframes iconSpring {
  0%   { transform: scale(0) rotate(-90deg); }
  100% { transform: scale(1) rotate(0); }
}

.close-btn i { display: inline-block; transition: transform 0.35s cubic-bezier(0.34, 1.56, 0.64, 1); }
.close-btn:hover i { transform: rotate(90deg) scale(1.1); }

.stagger-in > * { animation: fieldIn 0.5s cubic-bezier(0.22, 1, 0.36, 1) backwards; }
.stagger-in > *:nth-child(1) { animation-delay: 0.12s; }
.stagger-in > *:nth-child(2) { animation-delay: 0.2s; }
.stagger-in > *:nth-child(3) { animation-delay: 0.25s; }
.stagger-in > *:nth-child(4) { animation-delay: 0.32s; }
@keyframes fieldIn {
  from { opacity: 0; transform: translateY(16px); }
  to   { opacity: 1; transform: translateY(0); }
}

.warn-box { animation: warnIn 0.6s 0.1s cubic-bezier(0.22, 1, 0.36, 1) backwards; }
.warn-icon { animation: warnPulse 1.8s 0.7s ease-in-out infinite; }
@keyframes warnIn { 0% { opacity: 0; transform: translateY(16px); } 100% { opacity: 1; transform: translateX(0); } }
@keyframes warnPulse { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.18); } }

.btn-fx { transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s, background-color 0.2s, border-color 0.2s; }
.btn-fx:hover { transform: translateY(-2px); }
.btn-fx:active { transform: translateY(0) scale(0.95); }

.btn-shine::before {
  content: ''; position: absolute; inset: 0;
  background: linear-gradient(120deg, transparent 30%, rgba(255, 255, 255, 0.45) 50%, transparent 70%);
  transform: translateX(-130%); transition: transform 0.7s ease; pointer-events: none;
}
.btn-shine:hover::before { transform: translateX(130%); }
</style>
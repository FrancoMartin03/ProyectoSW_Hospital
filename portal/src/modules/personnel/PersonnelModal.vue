<!-- src/modules/personnel/PersonnelModal.vue -->
<template>
  <Teleport to="body">
    <Transition name="modal-fade" :duration="{ enter: 500, leave: 250 }">
      <div v-if="isOpen" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md overflow-y-auto">
        
        <!-- Contenedor del Modal -->
        <div class="modal-panel bg-[#0d3330] border border-[#164e4b] rounded-3xl shadow-2xl w-full max-w-2xl overflow-hidden text-[#e2e8f0] transform transition-all my-8">
          
          <!-- Encabezado  -->
          <header class="py-5 px-8 border-b border-[#164e4b] flex justify-between items-center transition-colors duration-300" :class="mode === 'delete' ? 'bg-[#3b0d0d]/80' : 'bg-[#071f1d]'">
            <div class="flex items-center gap-3">
              <div class="hdr-icon w-10 h-10 rounded-2xl flex items-center justify-center shadow-inner" :class="mode === 'delete' ? 'bg-red-900/50 text-red-400' : 'bg-[#134642] text-[#3bf4c7]'">
                <i :class="[headerIcon, 'text-lg']"></i>
              </div>
              <div>
                <h3 class="text-white font-bold text-lg tracking-tight m-0">{{ modalTitle }}</h3>
                <p class="text-xs text-gray-300 m-0">Complete la información requerida en el sistema</p>
              </div>
            </div>
            <button type="button" class="close-btn w-9 h-9 rounded-xl bg-[#051614] border border-[#164e4b] text-gray-400 hover:text-white hover:border-[#3bf4c7] transition-all flex items-center justify-center cursor-pointer" @click="close">
              <i class="bi bi-x-lg"></i>
            </button>
          </header>

          <form @submit.prevent="handleSubmit">
            <div class="p-8 space-y-6 max-h-[75vh] overflow-y-auto custom-scrollbar">
              
              <!-- Mensaje para Baja / Eliminación -->
              <div v-if="mode === 'delete'" class="warn-box bg-red-950/50 border border-red-900/60 p-5 rounded-2xl flex items-start gap-4 text-red-200 text-sm">
                <i class="warn-icon bi bi-exclamation-triangle-fill text-red-400 text-xl shrink-0 mt-0.5"></i>
                <div class="space-y-1">
                  <span class="font-bold text-white block">Atención sobre la baja de personal</span>
                  <p class="m-0 text-red-300">{{ deleteMessage }}</p>
                </div>
              </div>

              <!-- Campos del Formulario (Crear / Editar) -->
              <div v-else class="stagger-in grid grid-cols-1 sm:grid-cols-2 gap-5">
                
                <!-- DNI -->
                <div class="field space-y-1.5">
                  <label for="dni" class="block text-xs font-bold uppercase tracking-wider text-gray-300">DNI <span class="text-[#3bf4c7]">*</span></label>
                  <input 
                    type="text" 
                    id="dni" 
                    v-model="form.dni" 
                    :readonly="mode === 'edit'"
                    placeholder="Ej: 35123456"
                    required
                    class="w-full bg-[#051614] border border-[#164e4b] text-white text-sm rounded-2xl px-4 py-3 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 hover:border-[#3bf4c7]/40 disabled:opacity-50 transition-all placeholder:text-gray-600"
                  >
                </div>

                <!-- Nombre Completo -->
                <div class="field space-y-1.5">
                  <label for="nombreCompleto" class="block text-xs font-bold uppercase tracking-wider text-gray-300">Nombre Completo <span class="text-[#3bf4c7]">*</span></label>
                  <input 
                    type="text" 
                    id="nombreCompleto" 
                    v-model="form.nombreCompleto" 
                    placeholder="Ej: Juan Pérez"
                    required
                    class="w-full bg-[#051614] border border-[#164e4b] text-white text-sm rounded-2xl px-4 py-3 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 hover:border-[#3bf4c7]/40 transition-all placeholder:text-gray-600"
                  >
                </div>

                <!-- Tipo de Personal -->
                <div class="field space-y-1.5">
                  <label for="tipo_id" class="block text-xs font-bold uppercase tracking-wider text-gray-300">Tipo de Personal <span class="text-[#3bf4c7]">*</span></label>
                  <select 
                    id="tipo_id" 
                    v-model="form.tipo_id" 
                    @change="checkResidente"
                    required
                    class="w-full bg-[#051614] border border-[#164e4b] text-white text-sm rounded-2xl px-4 py-3 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 hover:border-[#3bf4c7]/40 transition-all cursor-pointer"
                  >
                    <option value="" disabled>Seleccione un tipo...</option>
                    <option v-for="tp in metadata.tipos_personal" :key="tp.id" :value="tp.id" class="bg-[#051614]">
                      {{ tp.nombre }}
                    </option>
                  </select>
                </div>

                <!-- Sector -->
                <div class="field space-y-1.5">
                  <label for="sector_id" class="block text-xs font-bold uppercase tracking-wider text-gray-300">Sector</label>
                  <select 
                    id="sector_id" 
                    v-model="form.sector_id" 
                    :disabled="isResidente"
                    class="w-full bg-[#051614] border border-[#164e4b] text-white text-sm rounded-2xl px-4 py-3 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 hover:border-[#3bf4c7]/40 disabled:opacity-40 transition-all cursor-pointer"
                  >
                    <option value="">Sin sector fijo (Residentes)</option>
                    <option v-for="sec in metadata.sectores" :key="sec.id" :value="sec.id" class="bg-[#051614]">
                      {{ sec.nombre }}
                    </option>
                  </select>
                  <span class="helper text-[11px] block pl-1 transition-all duration-300" :class="isResidente ? 'text-[#3bf4c7] translate-x-1' : 'text-gray-400'">Los residentes no requieren sector fijo asignado.</span>
                </div>

                <!-- Tipo de Menú -->
                <div class="field sm:col-span-2 space-y-1.5">
                  <label for="tipoMenu_id" class="block text-xs font-bold uppercase tracking-wider text-gray-300">Tipo de Menú <span class="text-[#3bf4c7]">*</span></label>
                  <select 
                    id="tipoMenu_id" 
                    v-model="form.tipoMenu_id" 
                    required
                    class="w-full bg-[#051614] border border-[#164e4b] text-white text-sm rounded-2xl px-4 py-3 focus:outline-none focus:border-[#3bf4c7] focus:ring-2 focus:ring-[#3bf4c7]/20 hover:border-[#3bf4c7]/40 transition-all cursor-pointer"
                  >
                    <option value="" disabled>Seleccione un menú...</option>
                    <option v-for="tm in metadata.tipos_menu" :key="tm.id" :value="tm.id" class="bg-[#051614]">
                      {{ tm.nombre }}
                    </option>
                  </select>
                </div>

              </div>

            </div>

            <!-- Pie del Modal -->
            <footer class="py-4 px-8 bg-[#071f1d] border-t border-[#164e4b] flex justify-end gap-3">
              <button type="button" class="btn-fx px-6 py-2.5 text-sm font-medium text-gray-300 bg-transparent border border-[#164e4b] rounded-xl hover:bg-[#164e4b]/40 hover:text-white transition-all cursor-pointer active:scale-95" @click="close">
                Cancelar
              </button>
              <button 

                type="submit" 
                class="btn-fx btn-submit relative overflow-hidden px-7 py-2.5 text-sm font-bold rounded-xl transition-all cursor-pointer shadow-lg active:scale-95 flex items-center gap-2"
                :class="mode === 'delete' ? 'btn-danger bg-red-600 text-white hover:bg-red-700 shadow-red-900/30' : 'btn-shine bg-[#3bf4c7] text-[#051614] hover:bg-[#22d3a7] shadow-[#3bf4c7]/20 hover:shadow-[#3bf4c7]/40'"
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

const props = defineProps({
  isOpen: Boolean,
  mode: { type: String, default: 'create' }, 
  personaData: { type: Object, default: null },
  metadata: { type: Object, default: () => ({ tipos_personal: [], sectores: [], tipos_menu: [] }) }
});

const emit = defineEmits(['close', 'save']);

const form = reactive({
  dni: '',
  nombreCompleto: '',
  tipo_id: '',
  sector_id: '',
  tipoMenu_id: ''
});

const isResidente = ref(false);

watch(() => props.personaData, (val) => {
  if (val && (props.mode === 'edit' || props.mode === 'delete')) {
    form.dni = val.dni || '';
    form.nombreCompleto = val.nombreCompleto || '';
    form.tipo_id = val.tipo_id || '';
    form.sector_id = val.sector_id || '';
    form.tipoMenu_id = val.tipoMenu_id || '';
    checkResidente();
  } else if (props.mode === 'create') {
    form.dni = '';
    form.nombreCompleto = '';
    form.tipo_id = '';
    form.sector_id = '';
    form.tipoMenu_id = '';
    isResidente.value = false;
  }
}, { immediate: true });

const modalTitle = computed(() => {
  if (props.mode === 'create') return 'Registrar Nuevo Personal';
  if (props.mode === 'edit') return 'Modificar Registro de Personal';
  return 'Confirmar Baja de Personal';
});

const headerIcon = computed(() => {
  if (props.mode === 'create') return 'bi bi-person-plus-fill';
  if (props.mode === 'edit') return 'bi bi-pencil-square';
  return 'bi bi-trash-fill';
});

const submitButtonText = computed(() => {
  if (props.mode === 'create') return 'Registrar Personal';
  if (props.mode === 'edit') return 'Guardar Cambios';
  return 'Sí, Proceder con la Baja';
});

const deleteMessage = computed(() => {
  return `Está a punto de dar de baja a "${props.personaData?.nombreCompleto || ''}". El sistema evaluará dependencias automáticas (si posee registros históricos pasará a estado inactivo, de lo contrario se eliminará definitivamente).`;
});

const checkResidente = () => {
  const selectedType = props.metadata.tipos_personal.find(t => t.id === form.tipo_id);
  if (selectedType && selectedType.nombre.toLowerCase().includes('residente')) {
    isResidente.value = true;
    form.sector_id = '';
  } else {
    isResidente.value = false;
  }
};

const close = () => {
  emit('close');
};

const handleSubmit = () => {
  emit('save', { mode: props.mode, data: { ...form } });
};

// Cerrar con la tecla Escape
const onKeydown = (e) => {
  if (e.key === 'Escape' && props.isOpen) close();
};
onMounted(() => window.addEventListener('keydown', onKeydown));
onBeforeUnmount(() => window.removeEventListener('keydown', onKeydown));
</script>

<style scoped>
/* ---------- Apertura / cierre ---------- */
.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.25s ease;
}
.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}
.modal-fade-enter-active .modal-panel {
  transition: transform 0.5s cubic-bezier(0.34, 1.56, 0.64, 1), opacity 0.3s ease;
}
.modal-fade-leave-active .modal-panel {
  transition: transform 0.22s ease-in, opacity 0.2s ease;
}
.modal-fade-enter-from .modal-panel {
  transform: translateY(32px) scale(0.92);
  opacity: 0;
}
.modal-fade-leave-to .modal-panel {
  transform: translateY(16px) scale(0.96);
  opacity: 0;
}

/* ---------- Encabezado ---------- */
.hdr-icon { animation: iconSpring 0.7s 0.15s cubic-bezier(0.34, 1.56, 0.64, 1) backwards; }
@keyframes iconSpring {
  0%   { transform: scale(0) rotate(-90deg); }
  100% { transform: scale(1) rotate(0); }
}
.close-btn i { display: inline-block; transition: transform 0.35s cubic-bezier(0.34, 1.56, 0.64, 1); }
.close-btn:hover i { transform: rotate(90deg) scale(1.1); }
.close-btn:active { transform: scale(0.9); }

/* ---------- Campos del formulario ---------- */
.stagger-in > * {
  animation: fieldIn 0.5s cubic-bezier(0.22, 1, 0.36, 1) backwards;
}
.stagger-in > *:nth-child(1) { animation-delay: 0.12s; }
.stagger-in > *:nth-child(2) { animation-delay: 0.2s; }
.stagger-in > *:nth-child(3) { animation-delay: 0.28s; }
.stagger-in > *:nth-child(4) { animation-delay: 0.36s; }
.stagger-in > *:nth-child(5) { animation-delay: 0.44s; }
@keyframes fieldIn {
  from { opacity: 0; transform: translateY(16px); }
  to   { opacity: 1; transform: translateY(0); }
}

.field label { transition: color 0.2s ease, transform 0.2s ease; }
.field:focus-within label { color: #3bf4c7; transform: translateX(2px); }
.field input:focus,
.field select:focus { transform: translateY(-1px); box-shadow: 0 6px 18px rgba(59, 244, 199, 0.08); }
.helper { display: block; }

/* ---------- Aviso de baja ---------- */
.warn-box { animation: warnIn 0.6s 0.1s cubic-bezier(0.22, 1, 0.36, 1) backwards; }
.warn-icon { animation: warnPulse 1.8s 0.7s ease-in-out infinite; }
@keyframes warnIn {
  0%   { opacity: 0; transform: translateY(16px); }
  55%  { transform: translateX(-5px); }
  75%  { transform: translateX(4px); }
  100% { opacity: 1; transform: translateX(0); }
}
@keyframes warnPulse {
  0%, 100% { transform: scale(1); filter: drop-shadow(0 0 0 rgba(248, 113, 113, 0)); }
  50%      { transform: scale(1.18); filter: drop-shadow(0 0 8px rgba(248, 113, 113, 0.6)); }
}

/* ---------- Botones ---------- */
.btn-fx {
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s, background-color 0.2s, border-color 0.2s;
}
.btn-fx:hover { transform: translateY(-2px); }
.btn-fx:active { transform: translateY(0) scale(0.95); }
.btn-submit i { display: inline-block; }
.btn-submit:hover i { animation: iconWiggle 0.6s ease; }
.btn-danger:hover i { animation: shake 0.5s ease; }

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
  25% { transform: rotate(-14deg) scale(1.2); }
  50% { transform: rotate(10deg) scale(1.2); }
  75% { transform: rotate(-6deg) scale(1.05); }
}
@keyframes shake {
  0%, 100% { transform: translateX(0) rotate(0); }
  20% { transform: translateX(-2px) rotate(-10deg); }
  40% { transform: translateX(2px) rotate(10deg); }
  60% { transform: translateX(-2px) rotate(-6deg); }
  80% { transform: translateX(2px) rotate(6deg); }
}

/* ---------- Accesibilidad ---------- */
@media (prefers-reduced-motion: reduce) {
  .hdr-icon, .stagger-in > *, .warn-box, .warn-icon,
  .btn-submit:hover i, .btn-danger:hover i { animation: none !important; }
  .modal-fade-enter-active .modal-panel, .modal-fade-leave-active .modal-panel,
  .btn-fx, .field label, .close-btn i { transition: none; }
  .btn-fx:hover, .field input:focus, .field select:focus { transform: none; }
  .btn-shine::before { display: none; }
}
</style>
<!-- src/modules/sectors/SectorDetailModal.vue -->
<template>
  <Teleport to="body">
    <Transition name="modal-fade">
      <div v-if="isOpen" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md overflow-y-auto">
        
        <!-- Contenedor del Modal de Vista -->
        <div class="bg-[#0d3330] border border-[#164e4b] rounded-3xl shadow-2xl w-full max-w-2xl overflow-hidden text-[#e2e8f0] transform transition-all my-8">
          
          <!-- Encabezado -->
          <header class="py-5 px-8 bg-[#071f1d] border-b border-[#164e4b] flex justify-between items-center">
            <div class="flex items-center gap-3">
              <div class="w-10 h-10 rounded-2xl bg-[#134642] border border-[#164e4b] text-[#3bf4c7] flex items-center justify-center shadow-inner">
                <i class="bi bi-hospital-fill text-lg"></i>
              </div>
              <div>
                <h3 class="text-white font-bold text-lg tracking-tight m-0">Información del Sector</h3>
                <p class="text-xs text-gray-300 m-0">Detalles del sector y personal asignado</p>
              </div>
            </div>
            <button type="button" class="w-9 h-9 rounded-xl bg-[#051614] border border-[#164e4b] text-gray-400 hover:text-white hover:border-[#3bf4c7] transition-all flex items-center justify-center cursor-pointer" @click="close">
              <i class="bi bi-x-lg"></i>
            </button>
          </header>

          <!-- Navegación de Pestañas (Tabs) -->
          <div class="flex border-b border-[#164e4b] bg-[#051614]/50 px-8 pt-3 gap-3">
            <button 
              type="button" 
              class="px-4 py-2 text-xs font-bold rounded-t-xl transition-all cursor-pointer border-t border-x flex items-center gap-2"
              :class="activeTab === 'general' ? 'bg-[#0d3330] text-[#3bf4c7] border-[#164e4b]' : 'bg-transparent text-gray-400 border-transparent hover:text-white'"
              @click="activeTab = 'general'"
            >
              <i class="bi bi-info-circle"></i> Datos Generales
            </button>
            <button 
              type="button" 
              class="px-4 py-2 text-xs font-bold rounded-t-xl transition-all cursor-pointer border-t border-x flex items-center gap-2"
              :class="activeTab === 'personal' ? 'bg-[#0d3330] text-[#3bf4c7] border-[#164e4b]' : 'bg-transparent text-gray-400 border-transparent hover:text-white'"
              @click="activeTab = 'personal'"
            >
              <i class="bi bi-people"></i> Personal Asignado
              <span class="px-2 py-0.5 rounded-full text-[10px] bg-[#134642] text-[#3bf4c7]">
                {{ totalPersonal }}
              </span>
            </button>
          </div>

          <!-- Cuerpo Principal -->
          <div class="p-8 space-y-6 max-h-[65vh] overflow-y-auto custom-scrollbar">
            
            <!-- TAB 1: DATOS GENERALES -->
            <div v-show="activeTab === 'general'" class="space-y-5">
              
              <!-- Perfil / Titular -->
              <div class="text-center space-y-3 bg-[#061c1a]/60 border border-[#164e4b]/50 p-6 rounded-3xl relative overflow-hidden">
                <div class="absolute -right-6 -bottom-6 w-28 h-28 bg-[#3bf4c7]/5 rounded-full blur-2xl pointer-events-none"></div>
                
                <div class="rounded-3xl w-20 h-20 bg-gradient-to-br from-[#3bf4c7] to-[#14b8a6] text-[#051614] font-black text-2xl inline-flex items-center justify-center shadow-lg shadow-[#3bf4c7]/10 tracking-wider">
                  #{{ sector?.sector_id }}
                </div>
                
                <div class="space-y-1">
                  <h4 class="text-white font-bold text-xl tracking-tight m-0">{{ sector?.nombre }}</h4>
                  <span class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold shadow-sm" :class="sector?.activo ? 'bg-emerald-950/80 text-emerald-400 border border-emerald-800' : 'bg-red-950/80 text-red-400 border border-red-800'">
                    <span class="w-1.5 h-1.5 rounded-full" :class="sector?.activo ? 'bg-emerald-400 animate-pulse' : 'bg-red-400'"></span>
                    {{ sector?.activo ? 'Activo' : 'Inactivo' }}
                  </span>
                </div>
              </div>

              <!-- Panel de Atributos Detallados -->
              <div class="bg-[#051614] border border-[#164e4b] rounded-2xl p-5 space-y-4">
                
                <div class="space-y-1 pb-3 border-b border-[#164e4b]/50">
                  <span class="text-xs font-bold uppercase tracking-wider text-gray-400 flex items-center gap-2">
                    <i class="bi bi-file-text text-[#3bf4c7]"></i> Descripción
                  </span>
                  <p class="text-white text-sm m-0 leading-relaxed">
                    {{ sector?.descripcion || 'Sin descripción registrada para este sector.' }}
                  </p>
                </div>

                <div class="space-y-2 pt-1">
                  <span class="text-xs font-bold uppercase tracking-wider text-gray-400 flex items-center gap-2">
                    <i class="bi bi-person-badge text-[#3bf4c7]"></i> Jefes de Servicio Asignados
                  </span>
                  <div v-if="sector?.jefes && sector.jefes.length > 0" class="flex flex-wrap gap-2 pt-1">
                    <div 
                      v-for="jefe in sector.jefes" 
                      :key="jefe.user_id" 
                      class="px-3 py-1.5 rounded-xl bg-[#134642] border border-[#164e4b] text-[#3bf4c7] text-xs font-medium flex items-center gap-2 shadow-sm"
                    >
                      <i class="bi bi-person-circle"></i> {{ jefe.nombre_completo }}
                    </div>
                  </div>
                  <span v-else class="text-xs text-gray-400 italic block">No tiene jefes de servicio asignados actualmente.</span>
                </div>

              </div>

            </div>

            <!-- TAB 2: PERSONAL ASIGNADO -->
            <div v-show="activeTab === 'personal'" class="space-y-4">
              
              <div v-if="loadingPersonal" class="flex items-center justify-center gap-3 py-10 text-[#3bf4c7]">
                <div class="w-6 h-6 border-2 border-[#3bf4c7] border-t-transparent rounded-full animate-spin"></div>
                <span class="text-xs font-medium">Cargando personal asignado al sector...</span>
              </div>

              <div v-else-if="personalList.length > 0" class="bg-[#051614] border border-[#164e4b] rounded-2xl overflow-hidden">
                <table class="w-full text-left border-collapse text-xs">
                  <thead>
                    <tr class="bg-[#071f1d] text-[#3bf4c7] border-b border-[#164e4b] uppercase tracking-wider font-bold">
                      <th class="py-3 px-4">DNI</th>
                      <th class="py-3 px-4">Nombre Completo</th>
                      <th class="py-3 px-4">Tipo</th>
                      <th class="py-3 px-4">Estado</th>
                    </tr>
                  </thead>
                  <tbody class="divide-y divide-[#164e4b]/40">
                    <tr v-for="persona in personalList" :key="persona.dni" class="hover:bg-[#164e4b]/20 transition-colors">
                      <td class="py-3 px-4 font-mono font-bold text-white">{{ persona.dni }}</td>
                      <td class="py-3 px-4 text-gray-200 font-medium">{{ persona.nombreCompleto }}</td>
                      <td class="py-3 px-4 text-gray-300">{{ persona.tipo || '-' }}</td>
                      <td class="py-3 px-4">
                        <span v-if="persona.activo" class="inline-block px-2 py-0.5 rounded-full text-[10px] font-semibold bg-emerald-950 text-emerald-400 border border-emerald-800">Activo</span>
                        <span v-else class="inline-block px-2 py-0.5 rounded-full text-[10px] font-semibold bg-red-950 text-red-400 border border-red-800">Inactivo</span>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>

              <div v-else class="text-center py-10 text-gray-400 text-xs italic bg-[#051614] border border-[#164e4b] rounded-2xl p-6">
                <i class="bi bi-people text-3xl text-gray-600 block mb-2"></i>
                No hay personal registrado en este sector.
              </div>

            </div>

          </div>

          <!-- Pie del Modal -->
          <footer class="py-4 px-8 bg-[#071f1d] border-t border-[#164e4b] flex justify-end">
            <button type="button" class="px-7 py-2.5 text-sm font-bold text-[#051614] bg-[#3bf4c7] rounded-xl hover:bg-[#22d3a7] transition-all cursor-pointer shadow-lg shadow-[#3bf4c7]/20 active:scale-95" @click="close">
              Cerrar
            </button>
          </footer>

        </div>

      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { ref, watch } from 'vue';
import api from '../../services/api';

const props = defineProps({
  isOpen: Boolean,
  sector: { type: Object, default: null }
});

const emit = defineEmits(['close']);

const activeTab = ref('general');
const personalList = ref([]);
const totalPersonal = ref(0);
const loadingPersonal = ref(false);

const fetchSectorPersonnel = async () => {
  if (!props.sector?.sector_id) return;
  loadingPersonal.value = true;
  try {
    const response = await api.get(`/api/sectors/${props.sector.sector_id}/personnel`);
    personalList.value = response.data.personal || [];
    totalPersonal.value = response.data.total || 0;
  } catch (error) {
    console.error('Error al cargar personal del sector', error);
    personalList.value = [];
    totalPersonal.value = 0;
  } finally {
    loadingPersonal.value = false;
  }
};

watch(() => props.isOpen, (val) => {
  if (val) {
    activeTab.value = 'general';
    fetchSectorPersonnel();
  }
});

const close = () => {
  emit('close');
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
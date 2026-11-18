<!-- src/modules/sectors/SectorDetailModal.vue -->
<template>
  <Teleport to="body">
    <Transition name="modal-fade" :duration="{ enter: 500, leave: 250 }">
      <div v-if="isOpen" class="fixed inset-0 z-50 flex items-center justify-center p-4 modal-overlay backdrop-blur-md overflow-y-auto" @click.self="close">
        
        <!-- Contenedor del Modal de Vista -->
        <div class="modal-panel bg-hospital-secondary border border-hospital-border rounded-3xl shadow-2xl w-full max-w-2xl overflow-hidden text-hospital-text transform transition-all my-8">
          
          <!-- Encabezado -->
          <header class="py-5 px-8 bg-hospital-bar border-b border-hospital-border flex justify-between items-center">
            <div class="flex items-center gap-3">
              <div class="hdr-icon w-10 h-10 rounded-2xl bg-hospital-soft border border-hospital-border text-hospital-accent flex items-center justify-center shadow-inner">
                <i class="bi bi-hospital-fill text-lg"></i>
              </div>
              <div>
                <h3 class="text-hospital-strong font-bold text-lg tracking-tight m-0">Información del Sector</h3>
                <p class="text-xs text-hospital-subtle m-0">Detalles del sector y personal asignado</p>
              </div>
            </div>
            <button type="button" class="close-btn w-9 h-9 rounded-xl bg-hospital-primary border border-hospital-border text-hospital-muted hover:text-hospital-strong hover:border-hospital-accent transition-all flex items-center justify-center cursor-pointer" @click="close">
              <i class="bi bi-x-lg"></i>
            </button>
          </header>

          <!-- Navegación de Pestañas (Tabs) -->
          <div class="flex border-b border-hospital-border bg-hospital-primary/50 px-8 pt-3 gap-3">
            <button 
              type="button" 
              class="px-4 py-2 text-xs font-bold rounded-t-xl transition-all cursor-pointer border-t border-x flex items-center gap-2"
              :class="activeTab === 'general' ? 'bg-hospital-secondary text-hospital-accent border-hospital-border' : 'bg-transparent text-hospital-muted border-transparent hover:text-hospital-strong'"
              @click="activeTab = 'general'"
            >
              <i class="bi bi-info-circle"></i> Datos Generales
            </button>
            <button 
              type="button" 
              class="px-4 py-2 text-xs font-bold rounded-t-xl transition-all cursor-pointer border-t border-x flex items-center gap-2"
              :class="activeTab === 'personal' ? 'bg-hospital-secondary text-hospital-accent border-hospital-border' : 'bg-transparent text-hospital-muted border-transparent hover:text-hospital-strong'"
              @click="activeTab = 'personal'"
            >
              <i class="bi bi-people"></i> Personal Asignado
              <span class="px-2 py-0.5 rounded-full text-[10px] bg-hospital-soft text-hospital-accent">
                {{ totalPersonal }}
              </span>
            </button>
          </div>

          <!-- Cuerpo Principal -->
          <div class="p-8 space-y-6 max-h-[65vh] overflow-y-auto custom-scrollbar">
            
            <!-- TAB 1: DATOS GENERALES -->
            <div v-show="activeTab === 'general'" class="space-y-5">
              
              <!-- Perfil / Titular -->
              <div class="profile-card text-center space-y-3 bg-hospital-primary/60 border border-hospital-border/50 p-6 rounded-3xl relative overflow-hidden">
                <div class="glow absolute -right-6 -bottom-6 w-28 h-28 bg-hospital-accent/5 rounded-full blur-2xl pointer-events-none"></div>
                
                <div class="avatar rounded-3xl w-20 h-20 bg-gradient-to-br from-hospital-accent to-hospital-accent-hover text-hospital-on-accent font-black text-2xl inline-flex items-center justify-center shadow-lg shadow-hospital-accent/10 tracking-wider">
                  #{{ sector?.sector_id }}
                </div>
                
                <div class="name-block space-y-1">
                  <h4 class="text-hospital-strong font-bold text-xl tracking-tight m-0 flex items-center justify-center gap-2">
                    {{ sector?.nombre }}
                    <span 
                      v-if="sector?.es_residentes" 
                      class="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-bold bg-sky-950/80 text-sky-400 border border-sky-800"
                    >
                      <i class="bi bi-mortarboard"></i> Residentes
                    </span>
                  </h4>
                  <span class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold shadow-sm" :class="sector?.activo ? 'bg-emerald-950/80 light:bg-emerald-100 text-emerald-400 light:text-emerald-700 border border-emerald-800 light:border-emerald-300' : 'bg-red-950/80 light:bg-red-100 text-red-400 light:text-red-600 border border-red-800 light:border-red-300'">
                    <span class="w-1.5 h-1.5 rounded-full" :class="sector?.activo ? 'bg-emerald-400 light:bg-emerald-500 animate-pulse' : 'bg-red-400 light:bg-red-500'"></span>
                    {{ sector?.activo ? 'Activo' : 'Inactivo' }}
                  </span>
                </div>
              </div>

              <!-- Panel de Atributos Detallados -->
              <div class="attrs bg-hospital-primary border border-hospital-border rounded-2xl p-5 space-y-4">
                
                <div class="space-y-1 pb-3 border-b border-hospital-border/50">
                  <span class="text-xs font-bold uppercase tracking-wider text-hospital-muted flex items-center gap-2">
                    <i class="bi bi-file-text text-hospital-accent"></i> Descripción
                  </span>
                  <p class="text-hospital-strong text-sm m-0 leading-relaxed">
                    {{ sector?.descripcion || 'Sin descripción registrada para este sector.' }}
                  </p>
                </div>

                <div class="space-y-2 pt-1">
                  <span class="text-xs font-bold uppercase tracking-wider text-hospital-muted flex items-center gap-2">
                    <i class="bi bi-person-badge text-hospital-accent"></i> Jefes de Servicio Asignados
                  </span>
                  <div v-if="sector?.jefes && sector.jefes.length > 0" class="flex flex-wrap gap-2 pt-1">
                    <div 
                      v-for="jefe in sector.jefes" 
                      :key="jefe.user_id" 
                      class="px-3 py-1.5 rounded-xl bg-hospital-soft border border-hospital-border text-hospital-accent text-xs font-medium flex items-center gap-2 shadow-sm"
                    >
                      <i class="bi bi-person-circle"></i> {{ jefe.nombre_completo }}
                    </div>
                  </div>
                  <span v-else class="text-xs text-hospital-muted italic block">No tiene jefes de servicio asignados actualmente.</span>
                </div>

              </div>

            </div>

            <!-- TAB 2: PERSONAL ASIGNADO -->
            <div v-show="activeTab === 'personal'" class="space-y-4">
              
              <div v-if="loadingPersonal" class="flex items-center justify-center gap-3 py-10 text-hospital-accent">
                <div class="w-6 h-6 border-2 border-hospital-accent border-t-transparent rounded-full animate-spin"></div>
                <span class="text-xs font-medium">Cargando personal asignado al sector...</span>
              </div>

              <div v-else-if="personalList.length > 0" class="bg-hospital-primary border border-hospital-border rounded-2xl overflow-hidden">
                <div class="overflow-x-auto">
                  <table class="w-full text-left border-collapse text-xs">
                    <thead>
                      <tr class="bg-hospital-bar text-hospital-accent border-b border-hospital-border uppercase tracking-wider font-bold">
                        <th class="py-3 px-4">Nombre Completo</th>
                        <th class="py-3 px-4">Tipo</th>
                      </tr>
                    </thead>
                    <tbody class="divide-y divide-hospital-border/40">
                      <tr v-for="(persona, index) in paginatedPersonal" :key="`${persona.nombreCompleto}-${index}`" class="hover:bg-hospital-accent/5 transition-colors">
                        <td class="py-3 px-4 text-hospital-text font-medium">{{ persona.nombreCompleto }}</td>
                        <td class="py-3 px-4 text-hospital-subtle">{{ persona.tipo || '-' }}</td>
                      </tr>
                    </tbody>
                  </table>
                </div>

                <PaginationComponent
                  :current-page="currentPage"
                  :total-pages="totalPages"
                  :per-page="perPage"
                  :total-items="personalList.length"
                  :per-page-options="[5, 10, 15, 25]"
                  :disabled="loadingPersonal"
                  aria-label="Paginación de personal asignado"
                  @page-change="changePage"
                  @per-page-change="changePerPage"
                />
              </div>

              <div v-else class="text-center py-10 text-hospital-muted text-xs italic bg-hospital-primary border border-hospital-border rounded-2xl p-6">
                <i class="bi bi-people text-3xl text-hospital-muted block mb-2"></i>
                No hay personal registrado en este sector.
              </div>

            </div>

          </div>

          <!-- Pie del Modal -->
          <footer class="py-4 px-8 bg-hospital-bar border-t border-hospital-border flex justify-end">
            <button type="button" class="btn-fx btn-shine relative overflow-hidden px-7 py-2.5 text-sm font-bold text-hospital-on-accent bg-hospital-accent rounded-xl hover:bg-hospital-accent-hover transition-all cursor-pointer shadow-lg shadow-hospital-accent/20 hover:shadow-hospital-accent/40 active:scale-95" @click="close">
              Cerrar
            </button>
          </footer>

        </div>

      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { ref, computed, watch, onMounted, onBeforeUnmount } from 'vue';
import api from '../../services/api';
import PaginationComponent from '../../components/common/PaginationComponent.vue';

const props = defineProps({
  isOpen: Boolean,
  sector: { type: Object, default: null }
});

const emit = defineEmits(['close']);

const activeTab = ref('general');
const personalList = ref([]);
const totalPersonal = ref(0);
const loadingPersonal = ref(false);

const currentPage = ref(1);
const perPage = ref(10);

const totalPages = computed(() => {
  return Math.max(1, Math.ceil(personalList.value.length / perPage.value));
});

const paginatedPersonal = computed(() => {
  const start = (currentPage.value - 1) * perPage.value;
  return personalList.value.slice(start, start + perPage.value);
});

const changePage = (page) => {
  currentPage.value = page;
};

const changePerPage = (newPerPage) => {
  perPage.value = newPerPage;
  currentPage.value = 1;
};

const fetchSectorPersonnel = async () => {
  if (!props.sector?.sector_id) return;
  loadingPersonal.value = true;
  currentPage.value = 1;
  try {
    const response = await api.get(`/sectors/${props.sector.sector_id}/personnel`);
    personalList.value = response.data.personal || [];
    totalPersonal.value = response.data.total || personalList.value.length;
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

.profile-card { animation: riseIn 0.55s 0.12s cubic-bezier(0.22, 1, 0.36, 1) backwards; }
.avatar { animation: avatarPop 0.7s 0.25s cubic-bezier(0.34, 1.56, 0.64, 1) backwards, avatarFloat 4s 1s ease-in-out infinite; }
.glow { animation: glowPulse 3.5s ease-in-out infinite; }
.name-block { animation: riseIn 0.5s 0.4s cubic-bezier(0.22, 1, 0.36, 1) backwards; }

@keyframes avatarPop { 0% { transform: scale(0) rotate(-20deg); } 100% { transform: scale(1) rotate(0); } }
@keyframes avatarFloat { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-4px); } }
@keyframes glowPulse { 0%, 100% { opacity: 0.6; transform: scale(1); } 50% { opacity: 1; transform: scale(1.35); } }

.attrs { animation: riseIn 0.55s 0.3s cubic-bezier(0.22, 1, 0.36, 1) backwards; }
@keyframes riseIn { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: translateY(0); } }

.btn-fx { transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s, background-color 0.2s; }
.btn-fx:hover { transform: translateY(-2px); }
.btn-fx:active { transform: translateY(0) scale(0.95); }

.btn-shine::before {
  content: ''; position: absolute; inset: 0;
  background: linear-gradient(120deg, transparent 30%, rgba(255, 255, 255, 0.45) 50%, transparent 70%);
  transform: translateX(-130%); transition: transform 0.7s ease; pointer-events: none;
}
.btn-shine:hover::before { transform: translateX(130%); }
</style>
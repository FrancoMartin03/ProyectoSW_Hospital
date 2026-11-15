<!-- src/components/common/UserProfileModal.vue -->
<template>
  <Transition name="modal-fade">
    <div v-if="isOpen" class="fixed inset-0 modal-overlay backdrop-blur-sm flex items-center justify-center z-50 p-4 transition-all" @click.self="$emit('close')">
      
      <!-- Contenedor del Modal con animación de escala y elevación -->
      <div class="modal-box bg-hospital-secondary/95 backdrop-blur-md border border-hospital-border rounded-2xl w-full max-w-md p-6 sm:p-7 relative text-hospital-text overflow-hidden">
        
        <!-- Elemento decorativo de fondo animado -->
        <div class="absolute -top-16 -right-16 w-40 h-40 bg-hospital-accent/15 rounded-full blur-3xl pointer-events-none animate-pulse"></div>

        <!-- CABECERA DEL MODAL -->
        <div class="flex justify-between items-center mb-6 pb-3 border-b border-hospital-border">
          <h3 class="text-base md:text-lg font-bold text-hospital-strong flex items-center gap-2.5 m-0">
            <i class="bi bi-person-badge text-hospital-accent text-xl"></i> Perfil de Usuario
          </h3>
          <button 
            @click="$emit('close')" 
            class="text-hospital-muted hover:text-hospital-strong w-8 h-8 rounded-xl flex items-center justify-center hover:bg-hospital-border/50 transition-all cursor-pointer text-xl active:scale-95"
            aria-label="Cerrar modal"
          >
            ×
          </button>
        </div>

        <!-- CONTENIDO PRINCIPAL DEL PERFIL -->
        <div class="space-y-4">
          
          <!-- Avatar y Nombre completo destacado con efecto hover -->
          <div class="flex items-center gap-4 p-4 bg-hospital-primary/70 border border-hospital-border/70 rounded-xl transition-all duration-300 hover:border-hospital-accent/40 shadow-inner group">
            <div class="user-avatar w-14 h-14 rounded-full bg-hospital-accent text-hospital-on-accent font-black text-xl flex items-center justify-center shadow-md shrink-0 group-hover:scale-105 transition-transform">
              {{ userInitial }}
            </div>
            <div class="overflow-hidden">
              <span class="text-[11px] uppercase tracking-wider text-hospital-muted font-semibold block">Nombre Completo</span>
              <h4 class="text-hospital-strong font-bold text-base sm:text-lg truncate m-0 group-hover:text-hospital-accent transition-colors">{{ userName }}</h4>
            </div>
          </div>

          <!-- Detalles en filas estilizadas con micro-interacciones -->
          <div class="space-y-2.5 text-sm">
            
            <!-- Correo electrónico -->
            <div class="flex justify-between items-center p-3 bg-hospital-primary/40 border border-hospital-border/40 rounded-xl transition-colors hover:bg-hospital-border/20">
              <span class="text-hospital-muted flex items-center gap-2.5">
                <i class="bi bi-envelope text-hospital-accent text-base"></i> Correo electrónico
              </span>
              <span class="text-hospital-strong font-medium text-xs truncate max-w-[200px]" :title="userEmail">
                {{ userEmail || 'N/A' }}
              </span>
            </div>

            <!-- Rol en el sistema -->
            <div class="flex justify-between items-center p-3 bg-hospital-primary/40 border border-hospital-border/40 rounded-xl transition-colors hover:bg-hospital-border/20">
              <span class="text-hospital-muted flex items-center gap-2.5">
                <i class="bi bi-shield-lock text-hospital-accent text-base"></i> Rol en el sistema
              </span>
              <span class="px-3 py-1 bg-hospital-accent/15 text-hospital-accent border border-hospital-accent/30 rounded-lg text-xs font-bold tracking-wide shadow-sm">
                {{ userRole }}
              </span>
            </div>

            <!-- Sector asignado (Si existe) -->
            <div v-if="userSector" class="flex justify-between items-center gap-2 p-3 bg-hospital-primary/40 border border-hospital-border/40 rounded-xl transition-colors hover:bg-hospital-border/20">
              <span class="text-hospital-muted flex items-center gap-2.5 shrink-0">
                <i class="bi bi-building text-hospital-accent text-base"></i> Sector asignado
              </span>

              <div class="flex items-center gap-2 min-w-0">
                <span class="text-hospital-strong font-medium text-xs truncate" :title="userSector">
                  {{ userSector }}
                </span>

                <!-- Botón Ver Sector (Exclusivo para Jefe de Servicio con sector asignado) -->
                <button
                  v-if="userRole === 'Jefe de Servicio' && userSectorId"
                  type="button"
                  @click="openMySector"
                  :disabled="loadingSector"
                  class="shrink-0 inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg bg-hospital-accent/15 hover:bg-hospital-accent text-hospital-accent hover:text-hospital-on-accent border border-hospital-accent/30 text-[11px] font-bold transition-all cursor-pointer active:scale-95 disabled:opacity-50"
                  title="Ver detalles de mi sector"
                >
                  <span v-if="loadingSector" class="w-3 h-3 border-2 border-current border-t-transparent rounded-full animate-spin"></span>
                  <i v-else class="bi bi-eye"></i>
                  <span>Ver sector</span>
                </button>
              </div>
            </div>

            <!-- Mensaje de error si falla la consulta -->
            <p v-if="sectorError" class="text-xs text-red-400 m-0 px-1">
              {{ sectorError }}
            </p>

          </div>

        </div>

        <!-- PIE DE PAGINA / ACCIÓN -->
        <div class="mt-6 pt-4 border-t border-hospital-border flex justify-end">
          <button 
            @click="$emit('close')" 
            class="btn-glow w-full sm:w-auto bg-hospital-accent text-hospital-on-accent font-bold px-6 py-3 rounded-xl text-sm transition-all duration-200 hover:bg-hospital-accent-hover active:scale-[0.98] cursor-pointer shadow-lg"
          >
            Cerrar
          </button>
        </div>

      </div>
    </div>
  </Transition>

  <!-- Modal de Detalle del Sector -->
  <SectorDetailModal
    :is-open="isSectorModalOpen"
    :sector="sectorDetails"
    @close="isSectorModalOpen = false"
  />
</template>

<script setup>
import { ref } from 'vue';
import api from '../../services/api';
import SectorDetailModal from '../../modules/sectores/SectorDetailModal.vue';

const props = defineProps({
  isOpen: {
    type: Boolean,
    required: true
  },
  userName: {
    type: String,
    default: 'Usuario'
  },
  userInitial: {
    type: String,
    default: 'U'
  },
  userEmail: {
    type: String,
    default: 'N/A'
  },
  userRole: {
    type: String,
    default: 'Usuario'
  },
  userSector: {
    type: String,
    default: null
  },
  userSectorId: {
    type: [Number, String],
    default: null
  }
});

defineEmits(['close']);

const isSectorModalOpen = ref(false);
const sectorDetails = ref(null);
const loadingSector = ref(false);
const sectorError = ref('');

const openMySector = async () => {
  if (!props.userSectorId) return;

  loadingSector.value = true;
  sectorError.value = '';

  try {
    const response = await api.get(`/sectors/${props.userSectorId}`);
    sectorDetails.value = response.data.sector;
    isSectorModalOpen.value = true;
  } catch (error) {
    console.error('Error al cargar el sector:', error);
    sectorError.value = error.response?.data?.message || 'No se pudo cargar la información del sector.';
  } finally {
    loadingSector.value = false;
  }
};
</script>

<style scoped>
/* Colores que dependen del tema */
.modal-overlay { background: var(--overlay); }
.modal-box { box-shadow: var(--shadow-strong); }
.btn-glow { transition: box-shadow 0.25s ease; }
.btn-glow:hover { box-shadow: 0 0 20px color-mix(in srgb, var(--accent) 40%, transparent); }

/* Transiciones fluidas del modal */
.modal-fade-enter-active {
  transition: opacity 0.3s ease;
}
.modal-fade-leave-active {
  transition: opacity 0.25s ease;
}

.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}

.modal-fade-enter-active .modal-box {
  animation: modalIn 0.35s cubic-bezier(0.22, 1, 0.36, 1) backwards;
}
.modal-fade-leave-active .modal-box {
  animation: modalOut 0.25s cubic-bezier(0.22, 1, 0.36, 1) forwards;
}

@keyframes modalIn {
  from {
    opacity: 0;
    transform: translateY(20px) scale(0.95);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

@keyframes modalOut {
  from {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
  to {
    opacity: 0;
    transform: translateY(15px) scale(0.96);
  }
}
</style>
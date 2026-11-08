<!-- src/modules/personnel/PersonnelDetailModal.vue -->
<template>
  <Teleport to="body">
    <Transition name="modal-fade" :duration="{ enter: 500, leave: 250 }">
      <div v-if="isOpen" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md overflow-y-auto" @click.self="close">
        
        <!-- Contenedor del Modal de Vista -->
        <div class="modal-panel bg-[#0d3330] border border-[#164e4b] rounded-3xl shadow-2xl w-full max-w-lg overflow-hidden text-[#e2e8f0] transform transition-all my-8">
          
          <!-- Header  -->
          <header class="py-5 px-7 bg-[#092b27] border-b border-[#164e4b] flex justify-between items-center">
            <div class="flex items-center gap-3">
              <div class="hdr-icon w-10 h-10 rounded-2xl bg-[#134642] border border-[#164e4b] text-[#3bf4c7] flex items-center justify-center shadow-inner">
                <i class="bi bi-person-badge-fill text-lg"></i>
              </div>
              <div>
                <h3 class="text-white font-bold text-lg tracking-tight m-0">Información de Personal</h3>
                <p class="text-xs text-gray-300 m-0">Información detallada del registro</p>
              </div>
            </div>
            <button type="button" class="close-btn w-9 h-9 rounded-xl bg-[#051614] border border-[#164e4b] text-gray-400 hover:text-white hover:border-[#3bf4c7] transition-all flex items-center justify-center cursor-pointer" @click="close">
              <i class="bi bi-x-lg"></i>
            </button>
          </header>

          <!-- Cuerpo Principal -->
          <div class="p-8 space-y-6">
            
            <!-- Perfil  -->
            <div class="profile-card text-center space-y-3 bg-[#061c1a]/60 border border-[#164e4b]/50 p-6 rounded-3xl relative overflow-hidden">
              <div class="glow absolute -right-6 -bottom-6 w-28 h-28 bg-[#3bf4c7]/5 rounded-full blur-2xl pointer-events-none"></div>
              
              <div class="avatar rounded-3xl w-20 h-20 bg-gradient-to-br from-[#3bf4c7] to-[#14b8a6] text-[#051614] font-black text-3xl inline-flex items-center justify-center shadow-lg shadow-[#3bf4c7]/10 tracking-wider">
                {{ initials }}
              </div>
              
              <div class="name-block space-y-1">
                <h4 class="text-white font-bold text-xl tracking-tight m-0">{{ persona?.nombreCompleto }}</h4>
                <span class="inline-block px-3 py-1 rounded-full text-xs font-semibold bg-[#134642] text-[#3bf4c7] border border-[#164e4b]">
                  {{ persona?.tipoPersona || 'Personal General' }}
                </span>
              </div>
            </div>

            <!-- Panel de Atributos Detallados -->
            <div class="attrs bg-[#051614] border border-[#164e4b] rounded-2xl p-5 space-y-4">
              
              <div class="attr-row flex justify-between items-center pb-3 border-b border-[#164e4b]/50" style="--i: 0">
                <span class="text-xs font-bold uppercase tracking-wider text-gray-400 flex items-center gap-2">
                  <i class="bi bi-card-heading text-[#3bf4c7]"></i> DNI de Identidad
                </span>
                <span class="text-white font-mono font-bold tracking-wider text-sm">{{ persona?.dni }}</span>
              </div>

              <div class="attr-row flex justify-between items-center pb-3 border-b border-[#164e4b]/50" style="--i: 1">
                <span class="text-xs font-bold uppercase tracking-wider text-gray-400 flex items-center gap-2">
                  <i class="bi bi-hospital text-[#3bf4c7]"></i> Sector Asignado
                </span>
                <span class="text-white font-medium text-sm">{{ persona?.sector }}</span>
              </div>

              <div class="attr-row flex justify-between items-center pb-3 border-b border-[#164e4b]/50" style="--i: 2">
                <span class="text-xs font-bold uppercase tracking-wider text-gray-400 flex items-center gap-2">
                  <i class="bi bi-cup-hot text-[#3bf4c7]"></i> Tipo de Menú
                </span>
                <span class="text-white font-medium text-sm">{{ persona?.tipoMenu || '-' }}</span>
              </div>

              <div class="attr-row flex justify-between items-center pt-1" style="--i: 3">
                <span class="text-xs font-bold uppercase tracking-wider text-gray-400 flex items-center gap-2">
                  <i class="bi bi-activity text-[#3bf4c7]"></i> Estado Operativo
                </span>
                <span class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold shadow-sm" :class="persona?.activo ? 'bg-emerald-950/80 text-emerald-400 border border-emerald-800' : 'bg-red-950/80 text-red-400 border border-red-800'">
                  <span class="w-1.5 h-1.5 rounded-full" :class="persona?.activo ? 'bg-emerald-400 animate-pulse' : 'bg-red-400'"></span>
                  {{ persona?.activo ? 'Activo' : 'Inactivo' }}
                </span>
              </div>

            </div>

          </div>

          <!-- Pie del Modal -->
          <footer class="py-4 px-7 bg-[#071f1d] border-t border-[#164e4b] flex justify-end">
            <button type="button" class="btn-fx btn-shine relative overflow-hidden px-7 py-2.5 text-sm font-bold text-[#051614] bg-[#3bf4c7] rounded-xl hover:bg-[#22d3a7] transition-all cursor-pointer shadow-lg shadow-[#3bf4c7]/20 hover:shadow-[#3bf4c7]/40 active:scale-95" @click="close">
              Cerrar
            </button>
          </footer>

        </div>

      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { computed, onMounted, onBeforeUnmount } from 'vue';

const props = defineProps({
  isOpen: Boolean,
  persona: { type: Object, default: null }
});

const emit = defineEmits(['close']);

const initials = computed(() => {
  if (!props.persona?.nombreCompleto) return 'P';
  return props.persona.nombreCompleto
    .split(' ')
    .map(n => n[0])
    .join('')
    .substring(0, 2)
    .toUpperCase();
});

const close = () => {
  emit('close');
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

/* ---------- Perfil ---------- */
.profile-card { animation: riseIn 0.55s 0.12s cubic-bezier(0.22, 1, 0.36, 1) backwards; }
.avatar {
  animation:
    avatarPop 0.7s 0.25s cubic-bezier(0.34, 1.56, 0.64, 1) backwards,
    avatarFloat 4s 1s ease-in-out infinite;
  transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.3s;
  cursor: default;
}
.avatar:hover { box-shadow: 0 0 0 6px rgba(59, 244, 199, 0.15), 0 10px 30px rgba(59, 244, 199, 0.25); }
.glow { animation: glowPulse 3.5s ease-in-out infinite; }
.name-block { animation: riseIn 0.5s 0.4s cubic-bezier(0.22, 1, 0.36, 1) backwards; }

@keyframes avatarPop {
  0%   { transform: scale(0) rotate(-20deg); }
  100% { transform: scale(1) rotate(0); }
}
@keyframes avatarFloat {
  0%, 100% { transform: translateY(0); }
  50%      { transform: translateY(-4px); }
}
@keyframes glowPulse {
  0%, 100% { opacity: 0.6; transform: scale(1); }
  50%      { opacity: 1; transform: scale(1.35); }
}

/* ---------- Atributos ---------- */
.attrs { animation: riseIn 0.55s 0.3s cubic-bezier(0.22, 1, 0.36, 1) backwards; }
.attr-row {
  animation: slideIn 0.5s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  animation-delay: calc(0.45s + var(--i, 0) * 90ms);
  transition: transform 0.25s ease, background-color 0.25s ease;
  border-radius: 0.5rem;
}
.attr-row:hover { transform: translateX(4px); }
.attr-row i { display: inline-block; transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1); }
.attr-row:hover i { transform: scale(1.3) rotate(-8deg); }

@keyframes riseIn {
  from { opacity: 0; transform: translateY(14px); }
  to   { opacity: 1; transform: translateY(0); }
}
@keyframes slideIn {
  from { opacity: 0; transform: translateX(22px); }
  to   { opacity: 1; transform: translateX(0); }
}

/* ---------- Botón ---------- */
.btn-fx {
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s, background-color 0.2s;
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

/* ---------- Accesibilidad ---------- */
@media (prefers-reduced-motion: reduce) {
  .hdr-icon, .profile-card, .avatar, .glow, .name-block, .attrs, .attr-row { animation: none; }
  .modal-fade-enter-active .modal-panel, .modal-fade-leave-active .modal-panel,
  .btn-fx, .attr-row, .avatar { transition: none; }
  .btn-shine::before { display: none; }
}
</style>
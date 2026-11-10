<!-- src/modules/personnel/ConfirmationModal.vue -->
<template>
  <Teleport to="body">
    <Transition name="modal-fade" :duration="{ enter: 500, leave: 250 }">
      <div v-if="isOpen" class="fixed inset-0 z-50 flex items-center justify-center p-4 modal-overlay backdrop-blur-md" @click.self="$emit('close')">
        <div class="modal-panel bg-hospital-secondary border border-hospital-border rounded-3xl shadow-2xl w-full max-w-md overflow-hidden text-hospital-text p-6 text-center space-y-4 transform transition-all">
          
          <!-- Icono  -->
          <div class="icon-wrap relative w-16 h-16 mx-auto rounded-2xl flex items-center justify-center shadow-inner" :class="[isError ? 'icon-error bg-red-950/80 light:bg-red-100 border border-red-800 light:border-red-300 text-red-400 light:text-red-600' : 'icon-success bg-hospital-soft border border-hospital-border text-hospital-accent']">
            <i class="bi text-2xl" :class="isError ? 'bi-exclamation-triangle-fill' : 'bi-check-circle-fill'"></i>

            <!-- Partículas de celebración (solo éxito) -->
            <template v-if="!isError">
              <span v-for="n in 8" :key="n" class="spark" :style="{ '--a': `${n * 45}deg`, '--d': `${n * 25}ms` }" aria-hidden="true"></span>
            </template>
          </div>

          <!-- Título y Mensaje -->
          <div class="text-block space-y-1">
            <h3 class="text-hospital-strong font-bold text-lg tracking-tight">{{ title }}</h3>
            <p class="text-xs text-hospital-subtle">{{ message }}</p>
          </div>

          <!-- Botón de Aceptación -->
          <div class="btn-block pt-2">
            <button 

              type="button" 
              class="btn-fx relative overflow-hidden w-full py-2.5 text-xs font-bold rounded-xl transition-all cursor-pointer shadow-lg active:scale-95"
              :class="isError ? 'bg-red-600 text-white hover:bg-red-700 shadow-red-900/30' : 'btn-shine bg-hospital-accent text-hospital-on-accent hover:bg-hospital-accent-hover shadow-hospital-accent/20'"
              @click="$emit('close')"
            >
              Aceptar
            </button>
          </div>

        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { onMounted, onBeforeUnmount } from 'vue';

const props = defineProps({
  isOpen: Boolean,
  title: { type: String, default: '¡Operación Exitosa!' },
  message: { type: String, default: 'Los cambios se guardaron correctamente en el sistema.' },
  isError: { type: Boolean, default: false }
});

const emit = defineEmits(['close']);

// Cerrar con la tecla Escape
const onKeydown = (e) => {
  if (e.key === 'Escape' && props.isOpen) emit('close');
};
onMounted(() => window.addEventListener('keydown', onKeydown));
onBeforeUnmount(() => window.removeEventListener('keydown', onKeydown));
</script>

<style scoped>
/* Colores que dependen del tema */
.modal-overlay { background: var(--overlay); }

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
  transform: translateY(32px) scale(0.9);
  opacity: 0;
}
.modal-fade-leave-to .modal-panel {
  transform: translateY(14px) scale(0.96);
  opacity: 0;
}

/* ---------- Icono ---------- */
.icon-wrap::after {
  content: '';
  position: absolute;
  inset: 0;
  border-radius: inherit;
  border: 2px solid currentColor;
  opacity: 0;
  pointer-events: none;
  animation: ringPing 1.8s ease-out 0.5s infinite;
}
.icon-success { animation: iconBounce 0.7s 0.15s cubic-bezier(0.34, 1.56, 0.64, 1) backwards; }
.icon-error   { animation: iconShake 0.7s 0.2s ease backwards; }
.icon-success i { display: inline-block; animation: checkSpin 0.7s 0.3s cubic-bezier(0.34, 1.56, 0.64, 1) backwards; }

@keyframes iconBounce {
  0%   { transform: scale(0) rotate(-25deg); }
  100% { transform: scale(1) rotate(0); }
}
@keyframes checkSpin {
  0%   { transform: scale(0) rotate(-120deg); }
  100% { transform: scale(1) rotate(0); }
}
@keyframes iconShake {
  0%   { transform: scale(0.4); opacity: 0; }
  40%  { transform: scale(1.1); opacity: 1; }
  55%  { transform: translateX(-6px); }
  70%  { transform: translateX(6px); }
  85%  { transform: translateX(-3px); }
  100% { transform: translateX(0) scale(1); }
}
@keyframes ringPing {
  0%   { transform: scale(1); opacity: 0.7; }
  80%, 100% { transform: scale(1.8); opacity: 0; }
}

/* ---------- Partículas ---------- */
.spark {
  position: absolute;
  left: 50%;
  top: 50%;
  width: 6px;
  height: 6px;
  margin: -3px 0 0 -3px;
  border-radius: 9999px;
  background: var(--accent);
  opacity: 0;
  pointer-events: none;
  animation: sparkBurst 0.9s cubic-bezier(0.22, 1, 0.36, 1) forwards;
  animation-delay: calc(0.35s + var(--d));
}
@keyframes sparkBurst {
  0%   { transform: rotate(var(--a)) translateY(0) scale(1); opacity: 1; }
  100% { transform: rotate(var(--a)) translateY(-46px) scale(0); opacity: 0; }
}

/* ---------- Texto y botón ---------- */
.text-block { animation: riseIn 0.5s 0.25s cubic-bezier(0.22, 1, 0.36, 1) backwards; }
.btn-block  { animation: riseIn 0.5s 0.4s cubic-bezier(0.22, 1, 0.36, 1) backwards; }
@keyframes riseIn {
  from { opacity: 0; transform: translateY(12px); }
  to   { opacity: 1; transform: translateY(0); }
}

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
  .icon-wrap::after, .icon-success, .icon-error, .icon-success i, .spark,
  .text-block, .btn-block { animation: none; }
  .spark { display: none; }
  .modal-fade-enter-active .modal-panel, .modal-fade-leave-active .modal-panel, .btn-fx { transition: none; }
}
</style>
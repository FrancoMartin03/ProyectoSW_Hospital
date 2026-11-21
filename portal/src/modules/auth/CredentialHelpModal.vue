<template>
  <Teleport to="body">
    <Transition name="modal">
      <div
        v-if="isOpen"
        @click.self="close"
        class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-sm"
      >
        <div class="modal-card bg-hospital-secondary border border-hospital-border rounded-3xl shadow-2xl w-full max-w-md p-6 sm:p-8 text-center space-y-5 text-hospital-text">
          <div class="w-16 h-16 mx-auto rounded-2xl bg-hospital-soft border border-hospital-border text-hospital-accent flex items-center justify-center">
            <i class="bi bi-question-circle-fill text-3xl"></i>
          </div>

          <div class="space-y-2">
            <h3 class="text-hospital-strong font-bold text-lg m-0">Recuperación de acceso</h3>
            <p class="text-sm text-hospital-subtle leading-relaxed m-0">
              Si olvidaste tus credenciales, por favor comunicate con el administrador del sistema para restablecer tu cuenta.
            </p>
          </div>

          <button
            type="button"
            @click="close"
            class="w-full py-3 text-sm font-bold rounded-xl bg-hospital-accent text-hospital-on-accent hover:bg-hospital-accent-hover transition-all cursor-pointer active:scale-95 border-none"
          >
            Entendido
          </button>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { onMounted, onBeforeUnmount } from 'vue';

const props = defineProps({
  isOpen: { type: Boolean, required: true }
});

const emit = defineEmits(['close']);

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
.modal-enter-active,
.modal-leave-active { transition: opacity 0.25s ease; }
.modal-enter-from,
.modal-leave-to { opacity: 0; }
.modal-enter-active .modal-card { animation: modalIn 0.4s cubic-bezier(0.34, 1.4, 0.64, 1); }
.modal-leave-active .modal-card { animation: modalOut 0.2s ease-in forwards; }

@keyframes modalIn {
  from { opacity: 0; transform: translateY(16px) scale(0.95); }
  to   { opacity: 1; transform: none; }
}
@keyframes modalOut {
  to { opacity: 0; transform: translateY(8px) scale(0.97); }
}

@media (prefers-reduced-motion: reduce) {
  .modal-enter-active .modal-card,
  .modal-leave-active .modal-card {
    animation: none !important;
  }
}
</style>
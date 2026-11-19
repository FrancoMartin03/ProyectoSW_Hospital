<template>
  <Teleport to="body">
    <Transition name="register-modal" :duration="{ enter: 500, leave: 280 }">
      <div
        v-if="props.open"
        class="register-modal-overlay fixed inset-0 flex items-center justify-center overflow-y-auto p-3 sm:p-5"
        :class="props.zIndex === 130 ? 'z-[130]' : 'z-[120]'"
        @click.self="requestClose"
      >
        <section
          class="register-modal-panel flex max-h-[calc(100dvh-1.5rem)] w-full flex-col overflow-hidden rounded-3xl border border-hospital-border bg-hospital-secondary text-hospital-text shadow-2xl sm:max-h-[calc(100dvh-2.5rem)]"
          :class="props.size === 'xl' ? 'max-w-2xl' : 'max-w-xl'"
          role="dialog"
          aria-modal="true"
          :aria-labelledby="titleId"
          :aria-busy="props.busy"
        >
          <header class="flex shrink-0 items-center justify-between gap-3 border-b border-hospital-border bg-hospital-bar px-5 py-4 sm:px-7">
            <div class="flex min-w-0 items-center gap-3">
              <span class="register-modal-icon flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-hospital-soft text-xl text-hospital-accent shadow-inner">
                <i class="bi" :class="props.icon" aria-hidden="true"></i>
              </span>
              <div class="min-w-0">
                <h2 :id="titleId" class="m-0 text-xl font-bold tracking-tight text-hospital-strong">{{ props.title }}</h2>
                <p v-if="props.description" class="m-0 text-sm text-hospital-muted">{{ props.description }}</p>
              </div>
            </div>
            <button
              type="button"
              class="register-modal-close touch-target flex h-12 w-12 shrink-0 items-center justify-center rounded-xl border border-hospital-border bg-hospital-primary text-hospital-muted transition-all hover:border-hospital-accent hover:text-hospital-strong cursor-pointer"
              :aria-label="`Cerrar ${props.title}`"
              :disabled="props.closeDisabled"
              @click="requestClose"
            >
              <i class="bi bi-x-lg" aria-hidden="true"></i>
            </button>
          </header>

          <div class="register-modal-body min-h-0 flex-1 overflow-y-auto" :class="props.bodyClass">
            <slot />
          </div>

          <footer v-if="$slots.footer" class="register-modal-footer flex shrink-0 flex-wrap justify-end gap-2 border-t border-hospital-border bg-hospital-bar px-5 py-4 sm:px-7">
            <slot name="footer" />
          </footer>
        </section>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { useId } from 'vue';

const props = defineProps({
  open: { type: Boolean, default: false },
  title: { type: String, required: true },
  description: { type: String, default: '' },
  icon: { type: String, required: true },
  size: { type: String, default: 'lg' },
  zIndex: { type: Number, default: 120 },
  busy: { type: Boolean, default: false },
  closeDisabled: { type: Boolean, default: false },
  bodyClass: { type: String, default: 'p-5 sm:p-7' }
});

const emit = defineEmits(['close']);
const titleId = `register-deliveries-modal-${useId()}`;

function requestClose() {
  if (!props.closeDisabled) emit('close');
}
</script>

<style scoped>
.register-modal-overlay {
  background: color-mix(in srgb, var(--overlay) 88%, transparent);
  backdrop-filter: blur(10px);
}

.register-modal-enter-active,
.register-modal-leave-active {
  transition: opacity 0.26s ease;
}

.register-modal-enter-from,
.register-modal-leave-to {
  opacity: 0;
}

.register-modal-enter-active .register-modal-panel {
  transition: transform 0.5s cubic-bezier(0.34, 1.56, 0.64, 1), opacity 0.3s ease;
}

.register-modal-leave-active .register-modal-panel {
  transition: transform 0.24s ease-in, opacity 0.22s ease;
}

.register-modal-enter-from .register-modal-panel {
  transform: translateY(28px) scale(0.94);
  opacity: 0;
}

.register-modal-leave-to .register-modal-panel {
  transform: translateY(14px) scale(0.97);
  opacity: 0;
}

.register-modal-icon {
  animation: register-modal-icon-spring 0.7s 0.12s cubic-bezier(0.34, 1.56, 0.64, 1) backwards;
}

@keyframes register-modal-icon-spring {
  from { transform: scale(0) rotate(-75deg); }
  to { transform: scale(1) rotate(0); }
}

.register-modal-close i {
  display: inline-block;
  transition: transform 0.35s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.register-modal-close:hover i {
  transform: rotate(90deg) scale(1.1);
}

.register-modal-close:disabled {
  cursor: not-allowed;
  opacity: 0.55;
}

.register-modal-panel :deep(.tool-option) {
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s, border-color 0.2s, background-color 0.2s;
}

.register-modal-panel :deep(.confirmation-button) {
  transition: transform 0.22s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s ease, background-color 0.2s ease, border-color 0.2s ease;
}

.register-modal-panel :deep(.confirmation-button:focus-visible) {
  outline: 2px solid var(--accent);
  outline-offset: 3px;
}

.register-modal-panel :deep(.confirmation-button:disabled) {
  cursor: not-allowed;
  opacity: 0.55;
}

.register-modal-panel :deep(.tools-stat) {
  transition: transform 0.25s ease, border-color 0.2s ease;
}

@media (hover: hover) {
  .register-modal-panel :deep(.confirmation-button:not(:disabled):hover) {
    transform: translateY(-2px);
    box-shadow: 0 8px 20px color-mix(in srgb, var(--accent) 18%, transparent);
  }

  .register-modal-panel :deep(.tool-option:hover) {
    transform: translateY(-3px) scale(1.015);
    box-shadow: 0 12px 28px color-mix(in srgb, var(--accent) 12%, transparent);
  }

  .register-modal-panel :deep(.tools-stat:hover) {
    transform: translateY(-2px);
    border-color: color-mix(in srgb, var(--accent) 55%, var(--border));
  }
}

.register-modal-panel :deep(.tool-option:active) {
  transform: translateY(0) scale(0.98);
}

.register-modal-panel :deep(.confirmation-button:not(:disabled):active) {
  transform: scale(0.97);
}

@media (prefers-reduced-motion: reduce) {
  .register-modal-icon {
    animation: none !important;
  }

  .register-modal-enter-active .register-modal-panel,
  .register-modal-leave-active .register-modal-panel {
    transition: none;
  }

  .register-modal-close:hover i {
    transform: none;
  }

  .register-modal-panel :deep(.confirmation-button:hover),
  .register-modal-panel :deep(.confirmation-button:active),
  .register-modal-panel :deep(.tool-option:hover),
  .register-modal-panel :deep(.tool-option:active),
  .register-modal-panel :deep(.tools-stat:hover) {
    transform: none;
  }
}
</style>

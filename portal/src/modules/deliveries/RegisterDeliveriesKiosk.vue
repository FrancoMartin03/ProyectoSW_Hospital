<template>
  <div
    :class="enabled ? 'kiosk-active kiosk-layout relative isolate z-10 mx-auto flex min-h-full w-full max-w-7xl flex-col px-4 py-4 md:px-8 md:py-6' : ''"
  >
    <div
      v-if="enabled"
      class="app-grid pointer-events-none absolute inset-0 -z-10"
      aria-hidden="true"
    ></div>
    <slot />
  </div>
</template>

<script setup>
defineProps({
  enabled: { type: Boolean, default: false }
});
</script>

<style scoped>
.kiosk-active {
  height: 100%;
  min-height: 0;
  overflow: hidden;
}

.kiosk-active :deep(.kiosk-content) {
  min-height: 0;
}

.kiosk-active :deep(.brand-mark) {
  animation: kiosk-logo 2.8s ease-in-out infinite;
}

@keyframes kiosk-logo {
  0%, 100% { transform: translateY(0) rotate(0); }
  50% { transform: translateY(-3px) rotate(-3deg); }
}

:deep(.kiosk-toggle) {
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s ease, border-color 0.2s ease, background-color 0.2s ease;
}

:deep(.kiosk-toggle-icon) {
  display: inline-block;
  transition: transform 0.35s cubic-bezier(0.34, 1.56, 0.64, 1);
}

:deep(.kiosk-toggle-label) {
  display: inline-block;
  animation: kiosk-toggle-label 0.35s ease both;
}

@keyframes kiosk-toggle-pop {
  from { opacity: 0.4; transform: scale(0.65) rotate(-25deg); }
  to { opacity: 1; transform: scale(1) rotate(0); }
}

@keyframes kiosk-toggle-label {
  from { opacity: 0.5; transform: translateY(5px); }
  to { opacity: 1; transform: translateY(0); }
}

@media (hover: hover) {
  :deep(.kiosk-toggle:hover) {
    transform: translateY(-2px) scale(1.02);
    box-shadow: 0 8px 20px color-mix(in srgb, var(--accent) 16%, transparent);
  }

  :deep(.kiosk-toggle:hover .kiosk-toggle-icon),
  :deep(.kiosk-toggle:focus-visible .kiosk-toggle-icon) {
    animation: kiosk-toggle-pop 0.45s cubic-bezier(0.34, 1.56, 0.64, 1) both;
  }
}

:deep(.kiosk-toggle:active) {
  transform: scale(0.97);
}

@media (min-width: 768px) and (min-height: 700px) {
  .kiosk-active {
    padding-block: 0.75rem;
  }

  .kiosk-active :deep(.kiosk-header) {
    flex-wrap: nowrap;
    margin-bottom: 0.75rem;
  }

  .kiosk-active :deep(.kiosk-content) {
    grid-template-columns: minmax(0, 1fr) minmax(0, 1fr);
    align-items: stretch;
    gap: 0.75rem;
    overflow: hidden;
  }

  .kiosk-active :deep(.kiosk-left-panel) {
    display: flex;
    min-height: 0;
    flex-direction: column;
    gap: 0.5rem;
    overflow-y: auto;
    overscroll-behavior: contain;
    scrollbar-width: thin;
  }

  .kiosk-active :deep(.kiosk-left-panel > *),
  .kiosk-active :deep(.kiosk-right-panel > *) {
    margin-block: 0;
  }

  .kiosk-active :deep(.kiosk-right-panel) {
    position: static;
    display: flex;
    min-height: 0;
    flex-direction: column;
    gap: 0.75rem;
    overflow: hidden;
  }

  .kiosk-active :deep(.registration-panel) {
    display: flex;
    min-height: 0;
    flex: 1;
    flex-direction: column;
    overflow: hidden;
    padding: 0.875rem;
  }

  .kiosk-active :deep(.registration-panel > div:first-child) {
    margin-bottom: 0.625rem;
  }

  .kiosk-active :deep(.registration-list) {
    max-height: none;
    min-height: 0;
    flex: 1;
    overscroll-behavior: contain;
    scrollbar-width: thin;
  }

  .kiosk-active :deep(.meal-selector-panel),
  .kiosk-active :deep(.search-panel) {
    padding: 0.75rem;
  }

  .kiosk-active :deep(.search-panel form > :not(:first-child)) {
    margin-top: 0.5rem;
  }

  .kiosk-active :deep(.kiosk-left-panel),
  .kiosk-active :deep(.kiosk-right-panel) {
    scrollbar-width: thin;
  }
}

@media (max-width: 767px), (max-height: 699px) {
  .kiosk-active {
    height: auto;
    min-height: 100%;
    overflow: visible;
  }

  .kiosk-active :deep(.kiosk-content) {
    min-height: auto;
    overflow: visible;
  }
}

@media (prefers-reduced-motion: reduce) {
  .kiosk-active :deep(.brand-mark) {
    animation: none !important;
  }

  :deep(.kiosk-toggle-icon),
  :deep(.kiosk-toggle-label) {
    animation: none !important;
  }

  :deep(.kiosk-toggle:hover),
  :deep(.kiosk-toggle:active) {
    transform: none;
  }
}
</style>

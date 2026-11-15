<template>
  <Teleport to="body">
    <Transition name="modal-fade">
      <div
        v-if="isOpen"
        class="fixed inset-0 z-50 flex items-center justify-center p-4 modal-overlay backdrop-blur-md overflow-y-auto"
        @click.self="close"
      >
        <section
          class="modal-panel bg-hospital-secondary border border-hospital-border rounded-3xl shadow-2xl w-full max-w-lg overflow-hidden text-hospital-text my-8"
          role="dialog"
          aria-modal="true"
          aria-labelledby="delivery-detail-title"
        >
          <header class="py-5 px-7 bg-hospital-bar border-b border-hospital-border flex justify-between items-center">
            <div class="flex items-center gap-3">
              <div class="w-10 h-10 rounded-2xl bg-hospital-soft border border-hospital-border text-hospital-accent flex items-center justify-center shadow-inner">
                <i class="bi bi-receipt-cutoff text-lg" aria-hidden="true"></i>
              </div>
              <div>
                <h3 id="delivery-detail-title" class="text-hospital-strong font-bold text-lg tracking-tight m-0">
                  Detalle de entrega
                </h3>
                <p class="text-xs text-hospital-subtle m-0">Información del retiro registrado</p>
              </div>
            </div>
            <button
              type="button"
              class="w-9 h-9 rounded-xl bg-hospital-primary border border-hospital-border text-hospital-muted hover:text-hospital-strong hover:border-hospital-accent transition-all flex items-center justify-center"
              aria-label="Cerrar detalle"
              @click="close"
            >
              <i class="bi bi-x-lg" aria-hidden="true"></i>
            </button>
          </header>

          <div class="p-6 sm:p-8">
            <div v-if="loading" class="py-10 text-center text-sm text-hospital-accent" role="status">
              Cargando detalle...
            </div>

            <div v-else-if="error" class="p-4 rounded-xl border border-red-800 light:border-red-300 bg-red-950/50 light:bg-red-100 text-red-200 light:text-red-700 text-sm" role="alert">
              <p class="m-0">{{ error }}</p>
              <button
                type="button"
                class="mt-3 text-hospital-accent hover:text-hospital-accent-hover underline underline-offset-2"
                @click="loadDelivery"
              >
                Reintentar
              </button>
            </div>

            <dl v-else-if="delivery" class="bg-hospital-primary border border-hospital-border rounded-2xl p-5 space-y-4">
              <div class="flex justify-between gap-4 pb-3 border-b border-hospital-border/50">
                <dt class="text-xs font-bold uppercase tracking-wider text-hospital-muted">Nombre titular</dt>
                <dd class="text-sm font-semibold text-hospital-strong text-right m-0">
                  {{ delivery.persona_nombre }} 
                </dd>
              </div>
              <div class="flex justify-between gap-4 pb-3 border-b border-hospital-border/50">
                <dt class="text-xs font-bold uppercase tracking-wider text-hospital-muted">DNI titular</dt>
                <dd class="text-sm font-semibold text-hospital-strong text-right m-0">
                  {{ delivery.persona_dni }}
                </dd>
              </div>
              <div class="flex justify-between gap-4 pb-3 border-b border-hospital-border/50">
                <dt class="text-xs font-bold uppercase tracking-wider text-hospital-muted">Responsable del retiro</dt>
                <dd class="text-sm text-hospital-strong text-right m-0">
                  {{ delivery.responsable_nombre || '—' }}
                  <span v-if="delivery.responsable_dni" class="block font-mono text-hospital-subtle">
                    DNI {{ delivery.responsable_dni }}
                  </span>
                </dd>
              </div>
              <div class="flex justify-between gap-4 pb-3 border-b border-hospital-border/50">
                <dt class="text-xs font-bold uppercase tracking-wider text-hospital-muted">Sector</dt>
                <dd class="text-sm font-medium text-hospital-strong text-right m-0">{{ delivery.sector_nombre }}</dd>
              </div>
              <div class="flex justify-between gap-4">
                <dt class="text-xs font-bold uppercase tracking-wider text-hospital-muted">Fecha y hora</dt>
                <dd class="text-sm font-medium text-hospital-strong text-right m-0">{{ formattedDate }}</dd>
              </div>
            </dl>
          </div>

          <footer class="py-4 px-7 bg-hospital-bar border-t border-hospital-border flex justify-end">
            <button
              type="button"
              class="px-7 py-2.5 text-sm font-bold text-hospital-on-accent bg-hospital-accent rounded-xl hover:bg-hospital-accent-hover transition-all"
              @click="close"
            >
              Cerrar
            </button>
          </footer>
        </section>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import { deliveryService } from '../../services/deliveryService';

const props = defineProps({
  isOpen: { type: Boolean, default: false },
  deliveryId: { type: [Number, String], default: null }
});

const emit = defineEmits(['close']);
const delivery = ref(null);
const loading = ref(false);
const error = ref('');
let requestVersion = 0;

const formattedDate = computed(() => {
  if (!delivery.value?.fecha_hora_entrega) return '—';
  const date = new Date(delivery.value.fecha_hora_entrega);
  return Number.isNaN(date.getTime()) ? delivery.value.fecha_hora_entrega : date.toLocaleString();
});

async function loadDelivery() {
  if (!props.deliveryId) return;

  const currentRequest = ++requestVersion;
  loading.value = true;
  error.value = '';
  delivery.value = null;

  try {
    const result = await deliveryService.getDelivery(props.deliveryId);
    if (currentRequest === requestVersion) delivery.value = result;
  } catch (requestError) {
    if (currentRequest === requestVersion) {
      error.value = requestError.response?.data?.error || 'No se pudo cargar el detalle de la entrega.';
    }
  } finally {
    if (currentRequest === requestVersion) loading.value = false;
  }
}

function close() {
  emit('close');
}

function onKeydown(event) {
  if (event.key === 'Escape' && props.isOpen) close();
}

watch(
  () => [props.isOpen, props.deliveryId],
  ([isOpen]) => {
    if (isOpen) loadDelivery();
    else requestVersion++;
  }
);

onMounted(() => window.addEventListener('keydown', onKeydown));
onBeforeUnmount(() => window.removeEventListener('keydown', onKeydown));
</script>

<style scoped>
.modal-overlay {
  background: var(--overlay);
}

.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.25s ease;
}

.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}

.modal-fade-enter-active .modal-panel {
  transition: transform 0.3s ease, opacity 0.25s ease;
}

.modal-fade-leave-active .modal-panel {
  transition: transform 0.2s ease, opacity 0.15s ease;
}

.modal-fade-enter-from .modal-panel,
.modal-fade-leave-to .modal-panel {
  transform: translateY(12px) scale(0.98);
  opacity: 0;
}
</style>
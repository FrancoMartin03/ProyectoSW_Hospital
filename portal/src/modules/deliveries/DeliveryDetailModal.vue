<template>
  <RegisterDeliveriesModal
    :open="isOpen"
    title="Detalle de entrega"
    description="Información del retiro registrado"
    icon="bi-receipt-cutoff"
    :busy="loading"
    body-class="p-0"
    @close="close"
  >
    <div class="space-y-5 p-4 sm:p-6">
      <div v-if="loading" class="rounded-2xl border border-hospital-border bg-hospital-primary p-10 text-center text-sm text-hospital-accent" role="status">
        Cargando detalle...
      </div>

      <div v-else-if="error" class="rounded-xl border border-red-800 bg-red-950/50 p-4 text-sm text-red-200 light:border-red-300 light:bg-red-100 light:text-red-700" role="alert">
        <p class="m-0">{{ error }}</p>
        <button
          type="button"
          class="mt-3 cursor-pointer text-hospital-accent underline underline-offset-2 hover:text-hospital-accent-hover"
          @click="loadDelivery"
        >
          Reintentar
        </button>
      </div>

      <dl v-else-if="delivery" class="space-y-4 rounded-2xl border border-hospital-border bg-hospital-primary p-5">
        <div class="flex flex-col gap-1 border-b border-hospital-border/50 pb-3 sm:flex-row sm:justify-between sm:gap-4">
          <dt class="text-xs font-bold uppercase tracking-wider text-hospital-muted">Nombre titular</dt>
          <dd class="m-0 break-words text-sm font-semibold text-hospital-strong sm:text-right">
            {{ delivery.persona_nombre }}
          </dd>
        </div>
        <div class="flex flex-col gap-1 border-b border-hospital-border/50 pb-3 sm:flex-row sm:justify-between sm:gap-4">
          <dt class="text-xs font-bold uppercase tracking-wider text-hospital-muted">DNI titular</dt>
          <dd class="m-0 break-words font-mono text-sm font-semibold text-hospital-strong sm:text-right">
            {{ delivery.persona_dni }}
          </dd>
        </div>
        <div class="flex flex-col gap-1 border-b border-hospital-border/50 pb-3 sm:flex-row sm:justify-between sm:gap-4">
          <dt class="text-xs font-bold uppercase tracking-wider text-hospital-muted">Responsable del retiro</dt>
          <dd class="m-0 break-words text-sm text-hospital-strong sm:text-right">
            {{ delivery.responsable_nombre || '—' }}
            <span v-if="delivery.responsable_dni" class="block font-mono text-hospital-subtle">
              DNI {{ delivery.responsable_dni }}
            </span>
          </dd>
        </div>
        <div class="flex flex-col gap-1 border-b border-hospital-border/50 pb-3 sm:flex-row sm:justify-between sm:gap-4">
          <dt class="text-xs font-bold uppercase tracking-wider text-hospital-muted">Sector</dt>
          <dd class="m-0 break-words text-sm font-medium text-hospital-strong sm:text-right">
            {{ delivery.sector_nombre }}
          </dd>
        </div>
        <div class="flex flex-col gap-1 sm:flex-row sm:justify-between sm:gap-4">
          <dt class="text-xs font-bold uppercase tracking-wider text-hospital-muted">Fecha y hora</dt>
          <dd class="m-0 break-words text-sm font-medium text-hospital-strong sm:text-right">
            {{ formattedDate }}
          </dd>
        </div>
      </dl>
    </div>
  </RegisterDeliveriesModal>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref, watch } from 'vue';
import { deliveryService } from '../../services/deliveryService';
import RegisterDeliveriesModal from './RegisterDeliveriesModal.vue';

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
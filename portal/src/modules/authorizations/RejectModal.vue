<!-- src/modules/authorizations/RejectModal.vue -->
<!-- Rechazo de un pedido confirmado: pide el motivo (obligatorio, hasta 255), confirma
     y llama a la API. Le avisa al padre con 'rechazado' (también ante un 409, para que recargue). -->
<template>
  <Teleport to="body">
    <Transition name="modal-fade">
      <div v-if="isOpen" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-hospital-overlay backdrop-blur-md" @click.self="cerrar">
        <div class="modal-container bg-hospital-secondary border border-hospital-border rounded-3xl shadow-2xl w-full max-w-md overflow-hidden text-hospital-text p-6 space-y-4">

          <div class="flex items-center gap-3">
            <div class="w-12 h-12 shrink-0 rounded-2xl flex items-center justify-center bg-red-950/80 light:bg-red-100 border border-red-800 light:border-red-300 text-red-400 light:text-red-600">
              <i class="bi bi-x-octagon-fill text-xl"></i>
            </div>
            <div>
              <h3 class="text-hospital-strong font-bold text-lg tracking-tight m-0">Rechazar pedido</h3>
              <p class="text-xs text-hospital-subtle m-0">{{ pedido.sector.nombre }} · {{ formatoCorto(pedido.fecha) }}</p>
            </div>
          </div>

          <template v-if="!confirmando">
            <label class="block space-y-1.5">
              <span class="block text-[11px] font-bold uppercase tracking-wider text-hospital-subtle">Motivo del rechazo</span>
              <textarea
                v-model="motivo"
                maxlength="255"
                rows="3"
                class="w-full bg-hospital-primary border text-hospital-strong text-sm rounded-xl px-3.5 py-2.5 focus:outline-none focus:ring-2 focus:ring-hospital-accent/20 transition-all shadow-inner"
                :class="error ? 'border-red-500' : 'border-hospital-border focus:border-hospital-accent'"
                placeholder="Ej.: el sector no tiene actividad ese día"
              ></textarea>
            </label>
            <div class="flex justify-between text-xs">
              <span class="text-red-400 light:text-red-600">{{ error }}</span>
              <span class="text-hospital-muted">{{ motivo.length }}/255</span>
            </div>
          </template>

          <p v-else class="text-sm text-hospital-subtle">
            El rechazo es <strong class="text-hospital-strong">definitivo</strong>: ninguna solicitud del pedido quedará autorizada. ¿Rechazar el pedido?
          </p>

          <div class="flex gap-2 pt-1">
            <button
              type="button"
              class="flex-1 py-2.5 text-xs font-bold rounded-xl bg-hospital-primary border border-hospital-border text-hospital-strong hover:bg-hospital-border/50 transition-all cursor-pointer disabled:opacity-50"
              :disabled="enviando"
              @click="confirmando ? (confirmando = false) : cerrar()"
            >
              {{ confirmando ? 'Volver' : 'Cancelar' }}
            </button>
            <button
              type="button"
              class="flex-1 py-2.5 text-xs font-bold rounded-xl bg-red-600 text-white hover:bg-red-700 transition-all cursor-pointer shadow-lg shadow-red-900/30 disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
              :disabled="enviando"
              @click="confirmando ? rechazar() : pedirConfirmacion()"
            >
              <span v-if="enviando" class="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin"></span>
              {{ enviando ? 'Rechazando…' : (confirmando ? 'Sí, rechazar' : 'Rechazar') }}
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { ref, watch } from 'vue';
import { authorizationService } from '../../services/authorizationService';
import { leerError } from '../../utils/apiError';
import { formatoCorto } from '../../utils/fechas';

const props = defineProps({
  isOpen: Boolean,
  pedido: { type: Object, required: true }
});
const emit = defineEmits(['cerrar', 'rechazado', 'error']);

const motivo = ref('');
const error = ref('');
const confirmando = ref(false);
const enviando = ref(false);

// cada vez que se abre, arranca limpio
watch(() => props.isOpen, (abierto) => {
  if (abierto) {
    motivo.value = '';
    error.value = '';
    confirmando.value = false;
  }
});

function cerrar() {
  if (!enviando.value) emit('cerrar');
}

// Validación en el cliente para avisar antes; la que vale es la del backend
function pedirConfirmacion() {
  error.value = '';
  if (!motivo.value.trim()) {
    error.value = 'El motivo es obligatorio.';
    return;
  }
  confirmando.value = true;
}

async function rechazar() {
  enviando.value = true;
  try {
    await authorizationService.rejectRequest(props.pedido.pedido_id, {
      motivo: motivo.value.trim(),
      ultima_modificacion: props.pedido.ultima_modificacion
    });
    emit('rechazado');
  } catch (err) {
    const e = leerError(err);
    confirmando.value = false;
    if (e.status === 409) {
      // otro usuario lo modificó o ya no se puede rechazar: el padre avisa y recarga
      emit('error', e);
    } else {
      error.value = e.campos.motivo ?? e.mensaje;
    }
  } finally {
    enviando.value = false;
  }
}
</script>

<style scoped>
.modal-fade-enter-active,
.modal-fade-leave-active { transition: opacity 0.25s ease; }
.modal-fade-enter-from,
.modal-fade-leave-to { opacity: 0; }
</style>

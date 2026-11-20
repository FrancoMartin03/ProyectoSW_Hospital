<template>
  <Teleport to="body">
    <dialog
      ref="dialogo"
      aria-labelledby="quota-modal-title"
      :aria-busy="saving"
      class="quota-dialog m-auto w-[calc(100%_-_2rem)] max-w-lg max-h-[90dvh] overflow-y-auto rounded-2xl border border-hospital-border bg-hospital-secondary p-0 text-hospital-text shadow-2xl"
      @cancel.prevent="cerrar"
      @click="onBackdropClick"
    >
      <header class="flex items-center justify-between gap-4 border-b border-hospital-border p-5">
        <h2 id="quota-modal-title" class="text-lg font-bold text-hospital-strong">
          {{ quota ? 'Editar cupo' : 'Crear cupo' }}
        </h2>
        <button type="button" aria-label="Cerrar formulario" :disabled="saving" @click="cerrar"
          class="close-btn rounded-lg border border-hospital-border px-3 py-1 cursor-pointer hover:bg-hospital-soft hover:border-hospital-accent/50 transition-all disabled:opacity-50 disabled:cursor-not-allowed">
          <span>×</span>
        </button>
      </header>

      <form @submit.prevent="enviar">
        <fieldset :disabled="saving" :class="['p-5 space-y-5', { 'modal-stagger': isOpen }]">
          <p v-if="errors.general" role="alert" class="err-shake text-sm text-red-400 bg-red-950/40 border border-red-900/50 rounded-xl px-3.5 py-2.5">
            {{ errors.general }}
          </p>

          <div class="field-anim" style="--i: 0">
            <label for="quota-form-sector" class="block text-sm font-semibold mb-2">Sector</label>
            <select v-if="useSectorCatalog" id="quota-form-sector" v-model="form.sector_id" required
              :aria-invalid="!!errors.sector_id" :aria-describedby="errors.sector_id ? 'quota-error-sector' : undefined"
              class="w-full rounded-xl border border-hospital-border bg-hospital-primary px-3 py-3 text-hospital-strong transition-all focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20">
              <option value="" disabled>Seleccioná un sector</option>
              <option v-for="sector in sectors" :key="sector.sector_id" :value="sector.sector_id"
                :disabled="!sector.activo || sector.es_residentes">
                {{ sector.nombre }}{{ !sector.activo ? ' (inactivo)' : sector.es_residentes ? ' (sin cupos)' : '' }}
              </option>
            </select>
            <input v-else id="quota-form-sector" v-model="form.sector_id" type="number" min="1" step="1" required
              :aria-invalid="!!errors.sector_id" :aria-describedby="errors.sector_id ? 'quota-error-sector' : undefined"
              class="w-full rounded-xl border border-hospital-border bg-hospital-primary px-3 py-3 text-hospital-strong transition-all focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20">
            <p v-if="errors.sector_id" id="quota-error-sector" class="err-shake mt-2 text-sm text-red-400" role="alert">{{ errors.sector_id }}</p>
          </div>

          <div class="field-anim" style="--i: 1">
            <label for="quota-form-meal" class="block text-sm font-semibold mb-2">Comida</label>
            <select id="quota-form-meal" v-model="form.tipo_comida" required
              :aria-invalid="!!errors.tipo_comida" :aria-describedby="errors.tipo_comida ? 'quota-error-meal' : undefined"
              class="w-full rounded-xl border border-hospital-border bg-hospital-primary px-3 py-3 text-hospital-strong transition-all focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20">
              <option value="" disabled>Seleccioná una comida</option>
              <option v-for="comida in meals" :key="comida" :value="comida">{{ comida }}</option>
            </select>
            <p v-if="errors.tipo_comida" id="quota-error-meal" class="err-shake mt-2 text-sm text-red-400" role="alert">{{ errors.tipo_comida }}</p>
          </div>

          <div class="field-anim" style="--i: 2">
            <label for="quota-form-quantity" class="block text-sm font-semibold mb-2">Cantidad</label>
            <input id="quota-form-quantity" v-model="form.cantidad" type="number" min="1" step="1" required
              :aria-invalid="!!errors.cantidad" :aria-describedby="errors.cantidad ? 'quota-error-quantity' : undefined"
              class="w-full rounded-xl border border-hospital-border bg-hospital-primary px-3 py-3 text-hospital-strong transition-all focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20">
            <p v-if="errors.cantidad" id="quota-error-quantity" class="err-shake mt-2 text-sm text-red-400" role="alert">{{ errors.cantidad }}</p>
          </div>
        </fieldset>

        <footer class="flex flex-col-reverse sm:flex-row justify-end gap-3 border-t border-hospital-border bg-hospital-primary p-5">
          <button type="button" :disabled="saving" @click="cerrar"
            class="btn-fx btn-shine relative overflow-hidden rounded-xl border border-hospital-border px-4 py-3 text-sm cursor-pointer hover:bg-hospital-soft hover:border-hospital-accent/40 active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed">
            Cancelar
          </button>
          <button type="submit" :disabled="saving"
            class="btn-fx btn-shine relative overflow-hidden rounded-xl bg-hospital-accent px-4 py-3 text-sm font-semibold text-hospital-on-accent cursor-pointer hover:bg-hospital-accent-hover shadow-md hover:shadow-hospital-accent/30 active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed">
            {{ saving ? 'Guardando…' : quota ? 'Guardar cambios' : 'Crear cupo' }}
          </button>
        </footer>
      </form>
    </dialog>
  </Teleport>
</template>

<script setup>
import { nextTick, onBeforeUnmount, reactive, ref, watch } from 'vue';

const props = defineProps({
  isOpen: Boolean,
  quota: { type: Object, default: null },
  sectors: { type: Array, default: () => [] },
  meals: { type: Array, required: true },
  useSectorCatalog: Boolean,
  saving: Boolean,
  errors: { type: Object, default: () => ({}) },
});

const emit = defineEmits(['close', 'save']);
const dialogo = ref(null);
const form = reactive({ sector_id: '', tipo_comida: '', cantidad: '' });
let closeTimer = null;

function cargarFormulario() {
  form.sector_id = props.quota?.sector_id ?? '';
  form.tipo_comida = props.quota?.tipoComida ?? props.quota?.tipo_comida ?? '';
  form.cantidad = props.quota?.cupo_maximo ?? props.quota?.cantidad ?? '';
}

function abrirDialogo() {
  clearTimeout(closeTimer);
  const el = dialogo.value;
  if (!el) return;
  el.classList.remove('is-closing');
  if (!el.open) {
    el.showModal();
  }
}

function cerrarDialogoInmediato() {
  clearTimeout(closeTimer);
  const el = dialogo.value;
  if (el) {
    el.classList.remove('is-closing');
    if (el.open) el.close();
  }
}

function cerrarDialogoConAnimacion() {
  const el = dialogo.value;
  if (!el || !el.open) return;
  el.classList.add('is-closing');
  clearTimeout(closeTimer);
  closeTimer = setTimeout(() => {
    el.classList.remove('is-closing');
    if (el.open) el.close();
  }, 240);
}

watch(
  [() => props.isOpen, () => props.quota],
  async ([abierto]) => {
    if (abierto) {
      cargarFormulario();
      await nextTick();
      if (props.isOpen) abrirDialogo();
    } else {
      cerrarDialogoConAnimacion();
    }
  },
  { immediate: true }
);

function cerrar() {
  if (!props.saving) emit('close');
}

function onBackdropClick(e) {
  if (e.target === dialogo.value) cerrar();
}

function enviar() {
  if (props.saving) return;
  emit('save', {
    sector_id: form.sector_id === '' ? '' : Number(form.sector_id),
    tipo_comida: form.tipo_comida,
    cantidad: form.cantidad === '' ? '' : Number(form.cantidad),
  });
}

onBeforeUnmount(() => cerrarDialogoInmediato());
</script>

<style scoped>
.quota-dialog {
  opacity: 0;
  transform: translateY(20px) scale(0.95);
  transition:
    opacity 0.28s cubic-bezier(0.22, 1, 0.36, 1),
    transform 0.34s cubic-bezier(0.34, 1.56, 0.64, 1),
    overlay 0.28s allow-discrete,
    display 0.28s allow-discrete;
}

.quota-dialog[open] {
  opacity: 1;
  transform: translateY(0) scale(1);
}

@starting-style {
  .quota-dialog[open] {
    opacity: 0;
    transform: translateY(20px) scale(0.95);
  }
}

.quota-dialog.is-closing {
  opacity: 0 !important;
  transform: translateY(14px) scale(0.96) !important;
  transition:
    opacity 0.22s ease-in,
    transform 0.22s ease-in;
}

.quota-dialog::backdrop {
  background: var(--overlay, rgb(0 0 0 / 65%));
  backdrop-filter: blur(4px);
  opacity: 0;
  transition:
    opacity 0.28s ease,
    backdrop-filter 0.28s ease,
    overlay 0.28s allow-discrete,
    display 0.28s allow-discrete;
}

.quota-dialog[open]::backdrop {
  opacity: 1;
}

@starting-style {
  .quota-dialog[open]::backdrop {
    opacity: 0;
  }
}

.quota-dialog.is-closing::backdrop {
  opacity: 0 !important;
  transition: opacity 0.22s ease-in;
}

.close-btn span {
  display: inline-block;
  transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.close-btn:hover:not(:disabled) span {
  transform: rotate(90deg) scale(1.12);
}

.modal-stagger .field-anim {
  animation: fieldRise 0.42s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  animation-delay: calc(var(--i, 0) * 65ms + 70ms);
}

@keyframes fieldRise {
  from {
    opacity: 0;
    transform: translateY(12px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.err-shake {
  animation: errShake 0.42s cubic-bezier(0.36, 0.07, 0.19, 0.97);
}

@keyframes errShake {
  0%, 100% { transform: translateX(0); }
  25% { transform: translateX(-5px); }
  50% { transform: translateX(5px); }
  75% { transform: translateX(-3px); }
}

.btn-fx {
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s, background-color 0.2s, border-color 0.2s;
}
.btn-fx:hover:not(:disabled) { transform: translateY(-2px); }
.btn-fx:active:not(:disabled) { transform: translateY(0) scale(0.95); }

.btn-shine::before {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(120deg, transparent 25%, rgba(255, 255, 255, 0.45) 50%, transparent 75%);
  transform: translateX(-140%);
  transition: transform 0.65s ease;
  pointer-events: none;
}
.btn-shine:hover:not(:disabled)::before { transform: translateX(140%); }

@media (prefers-reduced-motion: reduce) {
  .quota-dialog,
  .quota-dialog::backdrop,
  .close-btn span,
  .modal-stagger .field-anim,
  .err-shake,
  .btn-fx,
  .btn-shine::before {
    animation: none !important;
    transition: none !important;
    transform: none !important;
  }
  .quota-dialog[open] {
    opacity: 1 !important;
  }
  .btn-shine::before { display: none; }
}
</style>
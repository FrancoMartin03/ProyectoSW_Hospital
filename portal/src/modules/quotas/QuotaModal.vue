<template>
  <Teleport to="body">
    <!-- El diálogo nativo mantiene el foco dentro y permite cerrar con Escape. -->
    <dialog ref="dialogo" aria-labelledby="quota-modal-title" :aria-busy="saving"
      class="m-auto w-[calc(100%_-_2rem)] max-w-lg max-h-[90dvh] overflow-y-auto rounded-2xl border border-hospital-border bg-hospital-secondary p-0 text-hospital-text shadow-2xl"
      @cancel.prevent="cerrar">
      <header class="flex items-center justify-between gap-4 border-b border-hospital-border p-5">
        <h2 id="quota-modal-title" class="text-lg font-bold text-hospital-strong">
          {{ quota ? 'Editar cupo' : 'Crear cupo' }}
        </h2>
        <button type="button" aria-label="Cerrar formulario" :disabled="saving" @click="cerrar"
          class="rounded-lg border border-hospital-border px-3 py-1 disabled:opacity-50">×</button>
      </header>

      <form @submit.prevent="enviar">
        <fieldset :disabled="saving" class="p-5 space-y-5">
          <p v-if="error" role="alert" class="rounded-xl border border-hospital-border bg-hospital-primary p-3 text-sm">
            {{ error }}
          </p>
          <p v-if="errors.general" role="alert" class="text-sm">{{ errors.general }}</p>

          <div>
            <label for="quota-form-sector" class="block text-sm font-semibold mb-2">Sector</label>
            <select v-if="useSectorCatalog" id="quota-form-sector" v-model="form.sector_id" required autofocus
              :aria-invalid="!!errors.sector_id" :aria-describedby="errors.sector_id ? 'quota-error-sector' : undefined"
              class="w-full rounded-xl border border-hospital-border bg-hospital-primary px-3 py-3 text-hospital-strong">
              <option value="" disabled>Seleccioná un sector</option>
              <option v-for="sector in sectors" :key="sector.sector_id" :value="sector.sector_id"
                :disabled="!sector.activo || sector.es_residentes">
                {{ sector.nombre }}{{ !sector.activo ? ' (inactivo)' : sector.es_residentes ? ' (sin cupos)' : '' }}
              </option>
            </select>
            <!-- Si solo tiene permiso de cupos, la API valida el ID sin listar sectores. -->
            <input v-else id="quota-form-sector" v-model="form.sector_id" type="number" min="1" step="1" required autofocus
              :aria-invalid="!!errors.sector_id" :aria-describedby="errors.sector_id ? 'quota-error-sector' : undefined"
              class="w-full rounded-xl border border-hospital-border bg-hospital-primary px-3 py-3 text-hospital-strong">
            <p v-if="errors.sector_id" id="quota-error-sector" class="mt-2 text-sm" role="alert">{{ errors.sector_id }}</p>
          </div>

          <div>
            <label for="quota-form-meal" class="block text-sm font-semibold mb-2">Comida</label>
            <select id="quota-form-meal" v-model="form.tipo_comida" required
              :aria-invalid="!!errors.tipo_comida" :aria-describedby="errors.tipo_comida ? 'quota-error-meal' : undefined"
              class="w-full rounded-xl border border-hospital-border bg-hospital-primary px-3 py-3 text-hospital-strong">
              <option value="" disabled>Seleccioná una comida</option>
              <option v-for="comida in meals" :key="comida" :value="comida">{{ comida }}</option>
            </select>
            <p v-if="errors.tipo_comida" id="quota-error-meal" class="mt-2 text-sm" role="alert">{{ errors.tipo_comida }}</p>
          </div>

          <div>
            <label for="quota-form-quantity" class="block text-sm font-semibold mb-2">Cantidad</label>
            <input id="quota-form-quantity" v-model="form.cantidad" type="number" min="1" step="1" required
              :aria-invalid="!!errors.cantidad" :aria-describedby="errors.cantidad ? 'quota-error-quantity' : undefined"
              class="w-full rounded-xl border border-hospital-border bg-hospital-primary px-3 py-3 text-hospital-strong">
            <p v-if="errors.cantidad" id="quota-error-quantity" class="mt-2 text-sm" role="alert">{{ errors.cantidad }}</p>
          </div>
        </fieldset>

        <footer class="flex flex-col-reverse sm:flex-row justify-end gap-3 border-t border-hospital-border bg-hospital-primary p-5">
          <button type="button" :disabled="saving" @click="cerrar"
            class="rounded-xl border border-hospital-border px-4 py-3 text-sm disabled:opacity-50">Cancelar</button>
          <button type="submit" :disabled="saving"
            class="rounded-xl bg-hospital-accent px-4 py-3 text-sm font-semibold text-hospital-on-accent disabled:opacity-50">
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
  error: { type: String, default: '' },
  errors: { type: Object, default: () => ({}) },
});
const emit = defineEmits(['close', 'save']);
const dialogo = ref(null);
const form = reactive({ sector_id: '', tipo_comida: '', cantidad: '' });

// Copia los datos al abrir: editar el formulario no altera la fila del listado.
watch(() => props.isOpen, async (abierto) => {
  if (abierto) {
    form.sector_id = props.quota?.sector_id ?? '';
    form.tipo_comida = props.quota?.tipoComida ?? '';
    form.cantidad = props.quota?.cupo_maximo ?? '';
    await nextTick();
    if (props.isOpen && dialogo.value && !dialogo.value.open) dialogo.value.showModal();
  } else {
    dialogo.value?.close();
  }
}, { immediate: true });

function cerrar() {
  if (!props.saving) emit('close');
}

// La vista decide si este formulario se envía por POST o por PUT.
function enviar() {
  if (!props.saving) emit('save', { ...form });
}

onBeforeUnmount(() => dialogo.value?.close());
</script>

<style scoped>
dialog::backdrop { background: var(--overlay, rgb(0 0 0 / 65%)); backdrop-filter: blur(4px); }
</style>

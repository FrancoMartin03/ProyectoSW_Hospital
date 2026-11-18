<!-- src/modules/authorizations/ResidentLunchesView.vue -->
<!-- Generación de almuerzos de residentes para un día o un rango (hasta 31 días),
     con exclusión de residentes. Muestra cuántos se generaron y los omitidos con su motivo. -->
<template>
  <div class="p-4 md:p-6 space-y-6 text-hospital-text animate-fadeIn relative min-h-full">

    <header class="anim-rise bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-2xl shadow-xl p-5" style="--d: 0ms">
      <h5 class="text-xl font-bold text-hospital-strong mb-1 tracking-tight">Almuerzos de Residentes</h5>
      <p class="text-hospital-subtle text-sm m-0">Genera un almuerzo autorizado por residente activo y por día, en el pedido del sector Residentes.</p>
    </header>

    <div v-if="aviso" class="flex items-start gap-2 rounded-xl border p-3 text-sm bg-red-950/80 light:bg-red-100 text-red-400 light:text-red-700 border-red-800 light:border-red-300" role="alert">
      <i class="bi bi-exclamation-triangle-fill mt-0.5"></i>
      <div>
        <p class="m-0 font-semibold">{{ aviso }}</p>
        <p v-if="errores.excluir" class="m-0 text-xs">{{ errores.excluir }}</p>
      </div>
    </div>

    <div class="grid gap-6 lg:grid-cols-2">
      <!-- FECHAS -->
      <section class="anim-rise bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-2xl shadow-xl p-5 min-w-0" style="--d: 60ms">
        <div class="grid gap-3 sm:grid-cols-2">
          <label class="block space-y-1.5">
            <span class="block text-[11px] font-bold uppercase tracking-wider text-hospital-subtle"><i class="bi bi-calendar-event text-hospital-accent"></i> Desde</span>
            <input v-model="desde" type="date" :min="hoyIso()" :disabled="enviando" :class="[INPUT, errores.fecha_desde ? 'border-red-500' : 'border-hospital-border']" />
            <span v-if="errores.fecha_desde" class="block text-xs text-red-400 light:text-red-600">{{ errores.fecha_desde }}</span>
          </label>
          <label class="block space-y-1.5">
            <span class="block text-[11px] font-bold uppercase tracking-wider text-hospital-subtle"><i class="bi bi-calendar-check text-hospital-accent"></i> Hasta (opcional)</span>
            <input v-model="hasta" type="date" :min="desde" :disabled="enviando" :class="[INPUT, errores.fecha_hasta ? 'border-red-500' : 'border-hospital-border']" />
            <span v-if="errores.fecha_hasta" class="block text-xs text-red-400 light:text-red-600">{{ errores.fecha_hasta }}</span>
          </label>
        </div>

        <p class="text-xs text-hospital-muted m-0 mt-4 mb-4">
          {{ dias }} día(s) · {{ residentes.length - excluir.length }} de {{ residentes.length }} residente(s) activos · máximo 31 días.
        </p>
      
        <!-- Botón -->
        <button
          type="button"
          class="btn-shine relative overflow-hidden w-full sm:w-auto px-5 py-2.5 text-sm font-semibold text-hospital-on-accent bg-hospital-accent rounded-xl hover:bg-hospital-accent-hover transition-all cursor-pointer shadow-md flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
          :disabled="enviando"
          @click="pedirConfirmacion"
        >
          <span v-if="enviando" class="w-4 h-4 border-2 border-current border-t-transparent rounded-full animate-spin"></span>
          <i v-else class="bi bi-calendar-plus"></i>
          {{ enviando ? 'Generando…' : 'Generar almuerzos' }}
        </button>
      </section>

      <!-- EXCLUSIONES -->
      <section class="anim-rise bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-2xl shadow-xl p-5 space-y-3 min-w-0" style="--d: 120ms">
        <div class="flex items-center justify-between gap-2">
          <span class="text-[11px] font-bold uppercase tracking-wider text-hospital-subtle"><i class="bi bi-person-dash text-hospital-accent"></i> Excluir residentes</span>
          <span class="text-xs text-hospital-muted">{{ excluir.length }} excluido(s)</span>
        </div>
        <input v-model="busqueda" type="search" placeholder="Buscar por nombre o DNI" aria-label="Buscar residente por nombre o DNI" :class="[INPUT, 'border-hospital-border']" />

        <div v-if="cargandoResidentes" class="flex justify-center py-6">
          <div class="w-6 h-6 border-2 border-hospital-accent border-t-transparent rounded-full animate-spin"></div>
        </div>
        <div v-else-if="errorResidentes" class="space-y-2">
          <p class="text-xs text-red-400 light:text-red-600 m-0">{{ errorResidentes }}</p>
          <button v-if="reintentable" type="button" class="px-3 py-1.5 text-xs font-medium rounded-xl bg-hospital-primary border border-hospital-border text-hospital-strong hover:bg-hospital-border/60 cursor-pointer flex items-center gap-1.5" @click="cargarResidentes"><i class="bi bi-arrow-clockwise"></i> Reintentar</button>
        </div>
        <div v-else class="max-h-72 overflow-y-auto space-y-1 pr-1">
          <label
            v-for="r in residentesFiltrados"
            :key="r.dni"
            class="flex items-center gap-3 rounded-xl px-3 py-2 text-sm cursor-pointer border transition-all"
            :class="excluir.includes(r.dni) ? 'bg-red-950/40 light:bg-red-50 border-red-800/60 light:border-red-300' : 'bg-hospital-primary border-hospital-border hover:border-hospital-accent/40'"
          >
            <input v-model="excluir" type="checkbox" :value="r.dni" :disabled="enviando" class="w-4 h-4 shrink-0 accent-(--accent)" />
            <span class="min-w-0 flex-1 truncate text-hospital-strong">{{ r.nombreCompleto }}</span>
            <span class="font-mono text-xs text-hospital-muted">{{ r.dni }}</span>
          </label>
          <p v-if="residentesFiltrados.length === 0" class="text-xs text-hospital-muted italic m-0 py-2">No hay residentes activos{{ busqueda ? ' con esa búsqueda' : '' }}.</p>
        </div>
      </section>
    </div>

    <!-- RESULTADO -->
    <section v-if="resultado" class="anim-rise bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-2xl shadow-xl overflow-hidden" style="--d: 0ms">
      <div class="p-5 flex flex-wrap items-center gap-3 border-b border-hospital-border">
        <div class="w-10 h-10 rounded-xl flex items-center justify-center bg-hospital-soft border border-hospital-border text-hospital-accent">
          <i class="bi bi-check-circle-fill"></i>
        </div>
        <div>
          <p class="m-0 font-bold text-hospital-strong">Se generaron {{ resultado.generados }} almuerzo(s).</p>
          <p class="m-0 text-xs text-hospital-subtle">{{ resultado.omitidos.length }} omitido(s){{ resultado.pedidos.length ? ` · ${resultado.pedidos.length} pedido(s) de Residentes actualizados` : '' }}</p>
        </div>
      </div>

      <div v-if="resultado.omitidos.length" class="overflow-x-auto">
        <table class="w-full text-sm text-left">
          <thead>
            <tr class="bg-hospital-primary/80 text-xs uppercase tracking-wider text-hospital-accent border-b border-hospital-border">
              <th class="py-3 px-5 font-bold">Residente</th>
              <th class="py-3 px-4 font-bold">Fecha</th>
              <th class="py-3 px-5 font-bold">Motivo</th>
            </tr>
          </thead>
          <tbody class="divide-y divide-hospital-border/40">
            <tr v-for="o in resultado.omitidos" :key="o.dni + o.fecha">
              <td class="py-2.5 px-5 text-hospital-strong">{{ o.nombre_completo }} <span class="font-mono text-xs text-hospital-muted">{{ o.dni }}</span></td>
              <td class="py-2.5 px-4 text-hospital-subtle whitespace-nowrap">{{ formatoCorto(o.fecha) }}</td>
              <td class="py-2.5 px-5 text-hospital-subtle">{{ MOTIVOS[o.motivo] ?? o.motivo }}<span v-if="o.sector"> ({{ o.sector }})</span></td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <ConfirmDialog
      :is-open="confirmacionAbierta"
      title="¿Generar almuerzos?"
      :message="`Se generarán los almuerzos de ${residentes.length - excluir.length} residente(s) para ${dias} día(s)${hasta && hasta !== desde ? ` (del ${formatoCorto(desde)} al ${formatoCorto(hasta)})` : ` (${formatoCorto(desde)})`}.`"
      confirm-text="Generar"
      @cancel="confirmacionAbierta = false"
      @confirm="generar"
    />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { authorizationService } from '../../services/authorizationService';
import { personnelService } from '../../services/personnelService';
import { generalSettingsService } from '../../services/generalSettingsService';
import { hoyIso, aDate, formatoCorto } from '../../utils/fechas';
import { leerError, esReintentable } from '../../utils/apiError';
import ConfirmDialog from '../../components/common/ConfirmDialog.vue';

const INPUT = 'w-full bg-hospital-primary border text-hospital-strong text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all shadow-inner disabled:opacity-60';
const MAX_DIAS = 31;
const MOTIVOS = {
  excluido: 'Excluido a mano',
  ya_generado: 'Ya tenía el almuerzo generado',
  ya_asignado: 'Ya tiene almuerzo en otro sector',
  pedido_rechazado: 'El pedido de Residentes de ese día está rechazado'
};

const desde = ref(hoyIso());
const hasta = ref('');
const residentes = ref([]);   // [{ dni, nombreCompleto, ... }] de la API de Personal
const excluir = ref([]);      // DNIs marcados
const busqueda = ref('');
const cargandoResidentes = ref(false);
const errorResidentes = ref('');
const reintentable = ref(false);
const resultado = ref(null);
const errores = ref({});
const aviso = ref('');
const enviando = ref(false);
const confirmacionAbierta = ref(false);

const dias = computed(() => {
  if (!desde.value) return 0;
  if (!hasta.value) return 1;
  return Math.round((aDate(hasta.value) - aDate(desde.value)) / 86_400_000) + 1;
});

const residentesFiltrados = computed(() => {
  const q = busqueda.value.trim().toLowerCase();
  if (!q) return residentes.value;
  return residentes.value.filter((r) => r.nombreCompleto.toLowerCase().includes(q) || r.dni.includes(q));
});

// Residentes activos: el id del tipo "Residente" sale de /personnel-types,
// y la lista, del listado de Personal filtrado por ese tipo (todas las páginas).
async function cargarResidentes() {
  cargandoResidentes.value = true;
  errorResidentes.value = '';
  try {
    const tipos = await generalSettingsService.getPersonnelTypes();
    const tipo = (tipos ?? []).find((t) => t.nombre === 'Residente');
    if (!tipo) {
      errorResidentes.value = 'No existe el tipo de personal "Residente".';
      return;
    }
    const lista = [];
    let page = 1;
    let pages = 1;
    do {
      const data = await personnelService.getPersonnel({ tipo_id: tipo.id, activo: true, page, per_page: 100 });
      lista.push(...data.personnel);
      pages = data.pages;
      page++;
    } while (page <= pages);
    residentes.value = lista;
  } catch (err) {
    errorResidentes.value = `No se pudo cargar la lista de residentes: ${leerError(err).mensaje} Podés generar igual, sin exclusiones.`;
    reintentable.value = esReintentable(err);
  } finally {
    cargandoResidentes.value = false;
  }
}
onMounted(cargarResidentes);

// Validación en el cliente para avisar antes; la que vale es la del backend (400 con campos)
function validar() {
  const e = {};
  if (!desde.value) e.fecha_desde = 'Elegí la fecha.';
  else if (desde.value < hoyIso()) e.fecha_desde = 'No puede ser una fecha pasada.'; // las fechas ISO se comparan bien como texto
  if (hasta.value && desde.value && hasta.value < desde.value) e.fecha_hasta = 'Tiene que ser igual o posterior a la fecha desde.';
  else if (dias.value > MAX_DIAS) e.fecha_hasta = `El rango es de ${MAX_DIAS} días como máximo.`;
  errores.value = e;
  return Object.keys(e).length === 0;
}

function pedirConfirmacion() {
  aviso.value = '';
  if (validar()) confirmacionAbierta.value = true;
}

async function generar() {
  confirmacionAbierta.value = false;
  resultado.value = null;
  enviando.value = true;
  try {
    resultado.value = await authorizationService.generateResidentLunches({
      fecha_desde: desde.value,
      ...(hasta.value && { fecha_hasta: hasta.value }),
      excluir: excluir.value
    });
  } catch (err) {
    const e = leerError(err);
    aviso.value = e.mensaje;
    errores.value = e.campos; // el 400 del backend se muestra junto a cada campo
  } finally {
    enviando.value = false;
  }
}
</script>

<style scoped>
@keyframes fadeIn {
  from { opacity: 0; transform: translateY(6px); }
  to { opacity: 1; transform: translateY(0); }
}
.animate-fadeIn { animation: fadeIn 0.3s ease-out forwards; }

@keyframes rise {
  from { opacity: 0; transform: translateY(18px) scale(0.985); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}
.anim-rise {
  animation: rise 0.6s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  animation-delay: var(--d, 0ms);
}

.btn-shine::before {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(120deg, transparent 30%, rgba(255, 255, 255, 0.45) 50%, transparent 70%);
  transform: translateX(-130%);
  transition: transform 0.7s ease;
  pointer-events: none;
}
.btn-shine:hover:not(:disabled)::before { transform: translateX(130%); }

@media (prefers-reduced-motion: reduce) {
  .anim-rise, .animate-fadeIn { animation: none !important; }
  .btn-shine::before { display: none; }
}
</style>

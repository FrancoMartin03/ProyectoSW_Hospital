<!-- src/modules/authorizations/CalendarMonth.vue -->
<!-- Calendario de un mes: pide a la API los días con pedidos y solo deja elegir esos días.
     v-model = fecha elegida ('AAAA-MM-DD'). -->
<template>
  <div class="bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-2xl shadow-xl p-4">
    <div class="flex items-center justify-between mb-3">
      <button type="button" class="nav-btn w-8 h-8 rounded-xl bg-hospital-primary border border-hospital-border text-hospital-strong hover:border-hospital-accent/50 cursor-pointer flex items-center justify-center" title="Mes anterior" @click="moverMes(-1)">
        <i class="bi bi-chevron-left"></i>
      </button>
      <strong class="text-sm text-hospital-strong capitalize">{{ tituloMes }}</strong>
      <button type="button" class="nav-btn w-8 h-8 rounded-xl bg-hospital-primary border border-hospital-border text-hospital-strong hover:border-hospital-accent/50 cursor-pointer flex items-center justify-center" title="Mes siguiente" @click="moverMes(1)">
        <i class="bi bi-chevron-right"></i>
      </button>
    </div>

    <div class="grid grid-cols-7 gap-1 text-center text-xs">
      <span v-for="(d, i) in DIAS" :key="i" class="text-hospital-muted font-bold py-1">{{ d }}</span>
      <button
        v-for="dia in celdas"
        :key="dia"
        type="button"
        :disabled="!conDatos[dia]"
        class="relative rounded-lg py-1.5 transition-all"
        :class="[
          dia.slice(0, 7) !== mes ? 'opacity-40' : '',
          conDatos[dia] ? 'font-bold text-hospital-strong bg-hospital-soft border border-hospital-border hover:border-hospital-accent cursor-pointer' : 'text-hospital-muted cursor-default',
          dia === fecha ? 'ring-2 ring-hospital-accent' : ''
        ]"
        :title="conDatos[dia] ? `Confirmados ${conDatos[dia].pendientes} · Autorizados ${conDatos[dia].autorizados} · Rechazados ${conDatos[dia].rechazados}` : 'Sin pedidos'"
        @click="fecha = dia"
      >
        {{ Number(dia.slice(8)) }}
        <span v-if="conDatos[dia]?.pendientes" class="absolute top-0.5 right-0.5 w-1.5 h-1.5 rounded-full bg-amber-400"></span>
      </button>
    </div>

    <p class="mt-3 text-[11px] text-hospital-muted flex items-center gap-1.5">
      <span class="w-1.5 h-1.5 rounded-full bg-amber-400 inline-block"></span> Día con pedidos confirmados
    </p>
    <p v-if="error" class="mt-2 text-xs text-red-400 light:text-red-600">{{ error }}</p>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue';
import { authorizationService } from '../../services/authorizationService';
import { aDate, aIso, sumarDias, lunesDe } from '../../utils/fechas';
import { leerError } from '../../utils/apiError';

const props = defineProps({
  // solo se usan sector_id y estado, los filtros que acepta /authorization-dates
  filtros: { type: Object, default: () => ({}) }
});
const fecha = defineModel({ type: String, required: true });

const DIAS = ['L', 'M', 'M', 'J', 'V', 'S', 'D'];

const mes = ref(fecha.value.slice(0, 7)); // 'AAAA-MM'
const conDatos = ref({});                 // { 'AAAA-MM-DD': { pendientes, autorizados, rechazados, total } } (pendientes = pedidos Confirmados, clave de la API)
const error = ref('');

const primero = computed(() => `${mes.value}-01`);
const ultimo = computed(() => {
  const d = aDate(primero.value);
  return aIso(new Date(d.getFullYear(), d.getMonth() + 1, 0)); // día 0 del mes siguiente
});
// 6 semanas desde el lunes anterior al día 1: siempre 42 celdas
const celdas = computed(() => {
  const inicio = lunesDe(primero.value);
  return Array.from({ length: 42 }, (_, i) => sumarDias(inicio, i));
});
const tituloMes = computed(() =>
  aDate(primero.value).toLocaleDateString('es-AR', { month: 'long', year: 'numeric' })
);

async function cargarMes() {
  error.value = '';
  try {
    // se piden las 6 semanas visibles, así también se marcan los días de los meses vecinos
    const data = await authorizationService.dates({
      fecha_desde: celdas.value[0],
      fecha_hasta: celdas.value[celdas.value.length - 1],
      sector_id: props.filtros.sector_id,
      estado: props.filtros.estado
    });
    conDatos.value = Object.fromEntries(data.fechas.map((f) => [f.fecha, f]));
  } catch (err) {
    conDatos.value = {};
    error.value = leerError(err).mensaje;
  }
}

function moverMes(n) {
  const d = aDate(primero.value);
  mes.value = aIso(new Date(d.getFullYear(), d.getMonth() + n, 1)).slice(0, 7);
}

// si el padre salta a una fecha de otro mes (flechas), el calendario lo sigue
watch(fecha, (f) => { mes.value = f.slice(0, 7); });
watch([mes, () => props.filtros.sector_id, () => props.filtros.estado], cargarMes, { immediate: true });

// para que la vista pueda refrescar los puntos después de autorizar o rechazar
defineExpose({ recargar: cargarMes });
</script>

<style scoped>
.nav-btn { transition: transform 0.2s ease, border-color 0.2s ease; }
.nav-btn:hover { transform: translateY(-1px); }
</style>

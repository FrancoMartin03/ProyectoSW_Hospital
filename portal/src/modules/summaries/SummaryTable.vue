<!-- src/modules/summaries/SummaryTable.vue -->
<template>
  <div>
    <!-- PANEL DE INDICADORES Y GRÁFICOS -->
    <section v-if="rows.length > 0" class="p-4 md:p-6 border-b border-hospital-border">
      <div :key="activeTab" class="space-y-4">
        <!-- Indicadores -->
        <div class="grid grid-cols-2 xl:grid-cols-4 gap-3">
          <div
            v-for="(kpi, i) in kpis"
            :key="kpi.label"
            :style="{ '--i': i }"
            class="anim-card group bg-hospital-primary/60 border border-hospital-border rounded-xl p-4 flex items-start gap-3 transition-all duration-200 hover:-translate-y-0.5 hover:border-hospital-accent/45"
          >
            <div class="w-10 h-10 shrink-0 rounded-lg bg-hospital-soft text-hospital-accent flex items-center justify-center text-lg transition-transform duration-300 group-hover:scale-110 group-hover:-rotate-6">
              <i :class="['bi', kpi.icon]"></i>
            </div>
            <div class="min-w-0">
              <p class="text-[11px] font-bold uppercase tracking-wider text-hospital-muted m-0 truncate">{{ kpi.label }}</p>
              <p class="text-2xl font-mono leading-tight m-0 mt-0.5" :class="kpi.valueClass || 'text-hospital-strong font-bold'">{{ kpi.value }}</p>
              <p class="text-xs text-hospital-muted m-0 mt-0.5">{{ kpi.hint }}</p>
            </div>
          </div>
        </div>

        <!-- Gráficos -->
        <div class="grid grid-cols-1 xl:grid-cols-3 gap-4">
          <div class="anim-card xl:col-span-2 bg-hospital-primary/60 border border-hospital-border rounded-xl p-4 transition-colors duration-200 hover:border-hospital-accent/45" style="--i: 4">
            <div class="mb-2">
              <h4 class="text-sm font-bold text-hospital-strong m-0">{{ barTitle }}</h4>
              <p class="text-xs text-hospital-muted m-0">{{ rows.length }} {{ rows.length === 1 ? 'grupo' : 'grupos' }} en la consulta</p>
            </div>
            <ApexChart
              v-if="showAreaChart"
              :key="`line-${activeTab}-${agrupamiento}`"
              type="area"
              :height="340"
              :options="lineOptions"
              :series="barSeries"
            />
            <ApexChart
              v-else
              :key="barKey"
              type="bar"
              :height="barHeight"
              :options="barOptions"
              :series="barSeries"
            />
          </div>

          <div class="anim-card bg-hospital-primary/60 border border-hospital-border rounded-xl p-4 transition-colors duration-200 hover:border-hospital-accent/45" style="--i: 5">
            <div class="mb-2">
              <h4 class="text-sm font-bold text-hospital-strong m-0">{{ donutTitle }}</h4>
              <p class="text-xs text-hospital-muted m-0">Regulares, excepciones y residentes</p>
            </div>
            <ApexChart v-if="donutTotal > 0" :key="activeTab" type="donut" :height="320" :options="donutOptions" :series="donutSeries" />
            <div v-else class="h-[320px] flex items-center justify-center text-sm text-hospital-muted italic">Sin datos para graficar.</div>
          </div>
        </div>
      </div>
    </section>

    <!-- VISTA DE TABLA (escritorio) -->
    <div class="hidden md:block overflow-x-auto">
      <table class="w-full text-left border-collapse">
        <thead>
          <tr class="bg-hospital-primary/90 text-[11px] uppercase tracking-wider text-hospital-accent border-b border-hospital-border">
            <th class="py-4 px-4 pl-6 font-bold">Criterio / Grupo</th>

            <template v-if="activeTab === 'comparison'">
              <th class="py-4 px-3 font-bold text-center">Regulares</th>
              <th class="py-4 px-3 font-bold text-center">Excepciones</th>
              <th class="py-4 px-3 font-bold text-center">Residentes</th>
              <th class="py-4 px-3 font-bold text-center">Total Pedidas</th>
              <th class="py-4 px-3 font-bold text-center">Total Autorizadas</th>
              <th class="py-4 px-3 font-bold text-center">Dif. Ped–Aut</th>
              <th class="py-4 px-3 font-bold text-center">Total Entregadas</th>
              <th class="py-4 px-3 pr-6 font-bold text-center">Dif. Aut–Ent</th>
            </template>

            <template v-else-if="activeTab === 'requests'">
              <th class="py-4 px-4 font-bold text-center">Regulares</th>
              <th class="py-4 px-4 font-bold text-center">Excepciones</th>
              <th class="py-4 px-4 font-bold text-center">Residentes</th>
              <th class="py-4 px-4 pr-6 font-bold text-right">Total Solicitudes</th>
            </template>

            <template v-else-if="activeTab === 'authorizations'">
              <th class="py-4 px-4 font-bold text-center">Total Pedidos</th>
              <th class="py-4 px-4 font-bold text-center">Total Autorizados</th>
              <th class="py-4 px-4 font-bold text-center">Diferencia</th>
              <th class="py-4 px-4 font-bold text-center">Regulares</th>
              <th class="py-4 px-4 font-bold text-center">Excepciones</th>
              <th class="py-4 px-4 pr-6 font-bold text-center">Residentes</th>
            </template>

            <template v-else-if="activeTab === 'deliveries'">
              <th class="py-4 px-4 font-bold text-center">Total Autorizados</th>
              <th class="py-4 px-4 font-bold text-center">Total Entregas</th>
              <th class="py-4 px-4 font-bold text-center">Diferencia</th>
              <th class="py-4 px-4 font-bold text-center">Regulares</th>
              <th class="py-4 px-4 font-bold text-center">Excepciones</th>
              <th class="py-4 px-4 pr-6 font-bold text-center">Residentes</th>
            </template>
          </tr>
        </thead>

        <TransitionGroup tag="tbody" name="row" appear class="divide-y divide-hospital-border/40 text-sm">
          <template v-if="rows.length > 0">
            <tr
              v-for="(row, index) in rows"
              :key="row.grupo"
              :style="{ '--i': index }"
              class="table-row-item hover:bg-hospital-accent/5 transition-all duration-150 group [&>td:first-child]:transition-shadow [&:hover>td:first-child]:shadow-[inset_3px_0_0_var(--accent)]"
            >
              <td class="py-3.5 px-4 pl-6 font-semibold text-hospital-strong group-hover:text-hospital-accent transition-colors">
                <span class="inline-block transition-transform duration-200 group-hover:translate-x-1">{{ row.grupo }}</span>
              </td>

              <template v-if="activeTab === 'comparison'">
                <td class="py-3.5 px-3 text-center font-mono tabular-nums text-hospital-subtle">{{ row.regulares }}</td>
                <td class="py-3.5 px-3 text-center font-mono tabular-nums text-hospital-subtle">{{ row.excepciones }}</td>
                <td class="py-3.5 px-3 text-center font-mono tabular-nums text-hospital-subtle">{{ row.residentes }}</td>
                <td class="py-3.5 px-3 text-center font-mono tabular-nums font-bold text-hospital-strong">
                  <span class="inline-block rounded-lg bg-hospital-primary/80 px-2.5 py-1 border border-hospital-border/60">{{ row.pedidas }}</span>
                </td>
                <td class="py-3.5 px-3 text-center font-mono tabular-nums font-bold text-amber-400 light:text-amber-600">
                  <span class="inline-block rounded-lg bg-amber-500/10 px-2.5 py-1 border border-amber-500/25">{{ row.autorizados }}</span>
                </td>
                <td class="py-3.5 px-3 text-center font-mono tabular-nums">
                  <span class="inline-block rounded-md px-2 py-0.5 text-xs" :class="getDiferenciaColor(row.difAut)">{{ row.difAut }}</span>
                </td>
                <td class="py-3.5 px-3 text-center font-mono tabular-nums font-bold text-hospital-accent">
                  <span class="inline-block rounded-lg bg-hospital-soft px-2.5 py-1 border border-hospital-accent/25">{{ row.entregas }}</span>
                </td>
                <td class="py-3.5 px-3 pr-6 text-center font-mono tabular-nums">
                  <span class="inline-block rounded-md px-2 py-0.5 text-xs" :class="getDiferenciaColor(row.difEnt)">{{ row.difEnt }}</span>
                </td>
              </template>

              <template v-else-if="activeTab === 'requests'">
                <td class="py-3.5 px-4 text-center font-mono tabular-nums text-hospital-subtle">{{ row.regulares }}</td>
                <td class="py-3.5 px-4 text-center font-mono tabular-nums text-hospital-subtle">{{ row.excepciones }}</td>
                <td class="py-3.5 px-4 text-center font-mono tabular-nums text-hospital-subtle">{{ row.residentes }}</td>
                <td class="py-3.5 px-4 pr-6 text-right font-mono tabular-nums font-bold text-hospital-accent text-base">
                  <span class="inline-block rounded-xl bg-hospital-soft px-3 py-1 border border-hospital-accent/25">{{ row.total }}</span>
                </td>
              </template>

              <template v-else-if="activeTab === 'authorizations'">
                <td class="py-3.5 px-4 text-center font-mono tabular-nums text-hospital-subtle">{{ row.pedidos }}</td>
                <td class="py-3.5 px-4 text-center font-mono tabular-nums font-bold text-hospital-accent">
                  <span class="inline-block rounded-lg bg-hospital-soft px-2.5 py-1 border border-hospital-accent/25">{{ row.autorizados }}</span>
                </td>
                <td class="py-3.5 px-4 text-center font-mono tabular-nums">
                  <span class="inline-block rounded-md px-2 py-0.5 text-xs" :class="getDiferenciaColor(row.diferencia)">{{ row.diferencia }}</span>
                </td>
                <td class="py-3.5 px-4 text-center font-mono tabular-nums text-hospital-subtle">{{ row.regulares }}</td>
                <td class="py-3.5 px-4 text-center font-mono tabular-nums text-hospital-subtle">{{ row.excepciones }}</td>
                <td class="py-3.5 px-4 pr-6 text-center font-mono tabular-nums text-hospital-subtle">{{ row.residentes }}</td>
              </template>

              <template v-else-if="activeTab === 'deliveries'">
                <td class="py-3.5 px-4 text-center font-mono tabular-nums text-hospital-subtle">{{ row.autorizados }}</td>
                <td class="py-3.5 px-4 text-center font-mono tabular-nums font-bold text-hospital-accent">
                  <span class="inline-block rounded-lg bg-hospital-soft px-2.5 py-1 border border-hospital-accent/25">{{ row.entregas }}</span>
                </td>
                <td class="py-3.5 px-4 text-center font-mono tabular-nums">
                  <span class="inline-block rounded-md px-2 py-0.5 text-xs" :class="getDiferenciaColor(row.diferencia)">{{ row.diferencia }}</span>
                </td>
                <td class="py-3.5 px-4 text-center font-mono tabular-nums text-hospital-subtle">{{ row.regulares }}</td>
                <td class="py-3.5 px-4 text-center font-mono tabular-nums text-hospital-subtle">{{ row.excepciones }}</td>
                <td class="py-3.5 px-4 pr-6 text-center font-mono tabular-nums text-hospital-subtle">{{ row.residentes }}</td>
              </template>
            </tr>
          </template>
          <tr v-else key="empty" class="animate-[rowIn_0.5s_ease_backwards]">
            <td colspan="9" class="text-center py-10 text-hospital-muted italic">No se encontraron registros de resumen para la consulta seleccionada.</td>
          </tr>
        </TransitionGroup>
      </table>
    </div>

    <!-- VISTA DE TARJETAS (móvil) -->
    <TransitionGroup tag="div" name="card" appear class="block md:hidden p-4 space-y-3">
      <template v-if="rows.length > 0">
        <div
          v-for="(row, index) in rows"
          :key="row.grupo"
          :style="{ '--i': index }"
          class="bg-hospital-primary border border-hospital-border rounded-xl p-4 shadow-md space-y-3 relative transition-all duration-200 hover:border-hospital-accent/45 active:scale-[0.98] active:shadow-[0_0_0_3px_color-mix(in_srgb,var(--accent)_12%,transparent)]"
        >
          <div class="flex justify-between items-center border-b border-hospital-border/60 pb-2.5">
            <span class="text-[11px] font-bold uppercase tracking-wider text-hospital-accent">Criterio / Grupo</span>
            <h4 class="text-hospital-strong font-bold text-sm m-0">{{ row.grupo }}</h4>
          </div>

          <div v-if="activeTab === 'comparison'" class="grid grid-cols-2 gap-2.5 text-xs">
            <div class="rounded-lg bg-hospital-secondary/50 p-2"><span class="text-hospital-muted block">Regulares</span><span class="text-hospital-strong font-mono tabular-nums">{{ row.regulares }}</span></div>
            <div class="rounded-lg bg-hospital-secondary/50 p-2"><span class="text-hospital-muted block">Excepciones</span><span class="text-hospital-strong font-mono tabular-nums">{{ row.excepciones }}</span></div>
            <div class="rounded-lg bg-hospital-secondary/50 p-2"><span class="text-hospital-muted block">Residentes</span><span class="text-hospital-strong font-mono tabular-nums">{{ row.residentes }}</span></div>
            <div class="rounded-lg bg-hospital-secondary/50 p-2"><span class="text-hospital-muted block">Total Pedidas</span><span class="text-hospital-strong font-mono tabular-nums font-bold">{{ row.pedidas }}</span></div>
            <div class="rounded-lg bg-hospital-secondary/50 p-2"><span class="text-hospital-muted block">Total Autorizadas</span><span class="text-amber-400 light:text-amber-600 font-mono tabular-nums font-bold">{{ row.autorizados }}</span></div>
            <div class="rounded-lg bg-hospital-secondary/50 p-2"><span class="text-hospital-muted block">Dif. Ped–Aut</span><span :class="getDiferenciaColor(row.difAut)" class="font-mono tabular-nums font-bold">{{ row.difAut }}</span></div>
            <div class="rounded-lg bg-hospital-secondary/50 p-2"><span class="text-hospital-muted block">Total Entregadas</span><span class="text-hospital-accent font-mono tabular-nums font-bold">{{ row.entregas }}</span></div>
            <div class="rounded-lg bg-hospital-secondary/50 p-2"><span class="text-hospital-muted block">Dif. Aut–Ent</span><span :class="getDiferenciaColor(row.difEnt)" class="font-mono tabular-nums font-bold">{{ row.difEnt }}</span></div>
          </div>

          <div v-else-if="activeTab === 'requests'" class="grid grid-cols-2 gap-2.5 text-xs">
            <div class="rounded-lg bg-hospital-secondary/50 p-2"><span class="text-hospital-muted block">Regulares</span><span class="text-hospital-strong font-mono tabular-nums">{{ row.regulares }}</span></div>
            <div class="rounded-lg bg-hospital-secondary/50 p-2"><span class="text-hospital-muted block">Excepciones</span><span class="text-hospital-strong font-mono tabular-nums">{{ row.excepciones }}</span></div>
            <div class="rounded-lg bg-hospital-secondary/50 p-2"><span class="text-hospital-muted block">Residentes</span><span class="text-hospital-strong font-mono tabular-nums">{{ row.residentes }}</span></div>
            <div class="col-span-2 pt-2.5 border-t border-hospital-border/40 flex justify-between items-center">
              <span class="text-hospital-subtle font-bold">Total Solicitudes:</span>
              <span class="text-hospital-accent font-mono tabular-nums font-bold text-base">{{ row.total }}</span>
            </div>
          </div>

          <div v-else-if="activeTab === 'authorizations'" class="grid grid-cols-2 gap-2.5 text-xs">
            <div class="rounded-lg bg-hospital-secondary/50 p-2"><span class="text-hospital-muted block">Total Pedidos</span><span class="text-hospital-strong font-mono tabular-nums">{{ row.pedidos }}</span></div>
            <div class="rounded-lg bg-hospital-secondary/50 p-2"><span class="text-hospital-muted block">Total Autorizados</span><span class="text-hospital-accent font-mono tabular-nums font-bold">{{ row.autorizados }}</span></div>
            <div class="rounded-lg bg-hospital-secondary/50 p-2"><span class="text-hospital-muted block">Diferencia</span><span :class="getDiferenciaColor(row.diferencia)" class="font-mono tabular-nums font-bold">{{ row.diferencia }}</span></div>
            <div class="rounded-lg bg-hospital-secondary/50 p-2"><span class="text-hospital-muted block">Regulares</span><span class="text-hospital-strong font-mono tabular-nums">{{ row.regulares }}</span></div>
            <div class="rounded-lg bg-hospital-secondary/50 p-2"><span class="text-hospital-muted block">Excepciones</span><span class="text-hospital-strong font-mono tabular-nums">{{ row.excepciones }}</span></div>
            <div class="rounded-lg bg-hospital-secondary/50 p-2"><span class="text-hospital-muted block">Residentes</span><span class="text-hospital-strong font-mono tabular-nums">{{ row.residentes }}</span></div>
          </div>

          <div v-else-if="activeTab === 'deliveries'" class="grid grid-cols-2 gap-2.5 text-xs">
            <div class="rounded-lg bg-hospital-secondary/50 p-2"><span class="text-hospital-muted block">Total Autorizados</span><span class="text-hospital-strong font-mono tabular-nums">{{ row.autorizados }}</span></div>
            <div class="rounded-lg bg-hospital-secondary/50 p-2"><span class="text-hospital-muted block">Total Entregas</span><span class="text-hospital-accent font-mono tabular-nums font-bold">{{ row.entregas }}</span></div>
            <div class="rounded-lg bg-hospital-secondary/50 p-2"><span class="text-hospital-muted block">Diferencia</span><span :class="getDiferenciaColor(row.diferencia)" class="font-mono tabular-nums font-bold">{{ row.diferencia }}</span></div>
            <div class="rounded-lg bg-hospital-secondary/50 p-2"><span class="text-hospital-muted block">Regulares</span><span class="text-hospital-strong font-mono tabular-nums">{{ row.regulares }}</span></div>
            <div class="rounded-lg bg-hospital-secondary/50 p-2"><span class="text-hospital-muted block">Excepciones</span><span class="text-hospital-strong font-mono tabular-nums">{{ row.excepciones }}</span></div>
            <div class="rounded-lg bg-hospital-secondary/50 p-2"><span class="text-hospital-muted block">Residentes</span><span class="text-hospital-strong font-mono tabular-nums">{{ row.residentes }}</span></div>
          </div>
        </div>
      </template>
      <div v-else key="empty" class="text-center py-6 text-hospital-muted text-sm italic">No se encontraron registros de resumen.</div>
    </TransitionGroup>
  </div>
</template>

<script setup>
import { computed, defineAsyncComponent, h } from 'vue';
import { useTheme } from '@/composables/UseTheme';

const props = defineProps({
  activeTab: { type: String, required: true },
  resumenData: { type: Array, default: () => [] },
  totales: { type: Object, default: null },
  agrupamiento: { type: String, default: 'sector' },
  metadata: { type: Object, default: () => ({ sectores: [], tipos_menu: [] }) }
});

// Identifica el sector de residentes desde metadata (por flag es_residentes o coincidencia en el nombre)
const residentSector = computed(() =>
  props.metadata.sectores?.find(
    (s) => s.es_residentes === true || s.nombre?.trim().toLowerCase().includes('residente')
  )
);

// Función para mapear IDs a nombres o formatear fechas ISO/GMT en español
const formatGrupoLabel = (rawGrupo, agrupamiento) => {
  // 1. Caso Sector: resuelve tanto IDs como grupos nulos/'Residentes' hacia el sector de residentes
  if (agrupamiento === 'sector') {
    if (
      rawGrupo === null ||
      rawGrupo === undefined ||
      rawGrupo === '' ||
      String(rawGrupo).trim().toLowerCase().includes('residente') ||
      String(rawGrupo).trim().toLowerCase() === 'sin especificar'
    ) {
      return residentSector.value?.nombre || 'Residentes';
    }

    const sectorEncontrado = props.metadata.sectores?.find((s) => String(s.id) === String(rawGrupo));
    return sectorEncontrado ? sectorEncontrado.nombre : `Sector #${rawGrupo}`;
  }

  if (rawGrupo === null || rawGrupo === undefined || rawGrupo === '') {
    return 'Sin Especificar';
  }

  // 2. Caso Tipo de Menú, en vez de id, nombre del tipo
  if (agrupamiento === 'tipo_menu') {
    const menuEncontrado = props.metadata.tipos_menu?.find((m) => String(m.id) === String(rawGrupo));
    return menuEncontrado ? menuEncontrado.nombre : `Menú #${rawGrupo}`;
  }

  // 3. Caso Fechas (Día, Semana, Mes) -> Formato "Mar, 10 Nov 2026"
  if (['dia', 'semana', 'mes'].includes(agrupamiento)) {
    const dateObj = new Date(rawGrupo);
    if (!isNaN(dateObj.getTime())) {
      const formatted = dateObj.toLocaleDateString('es-AR', {
        weekday: 'short',
        day: '2-digit',
        month: 'short',
        year: 'numeric',
        timeZone: 'UTC'
      });

      return formatted.replace(/(^\w|\s\w)/g, (m) => m.toUpperCase()).replace('.', '');
    }
  }

  return String(rawGrupo);
};

const ApexChart = defineAsyncComponent({
  loader: () => import('vue3-apexcharts'),
  loadingComponent: { render: () => h('div', { class: 'animate-pulse rounded-xl bg-hospital-border/30 h-[280px]' }) },
  delay: 150
});

const { theme } = useTheme();

const FIELDS = {
  comparison: {
    regulares: ['Pedidas Regulares', 'pedidas_regulares'],
    excepciones: ['Pedidas Excepciones', 'pedidas_excepciones'],
    residentes: ['Pedidas Residentes', 'pedidas_residentes'],
    pedidas: ['Total Pedidas', 'total_pedidas'],
    autorizados: ['Total Autorizadas', 'total_autorizadas'],
    difAut: ['Dif. Pedidas - Autorizadas', 'dif_pedidas_autorizadas'],
    entregas: ['Total Entregadas', 'total_entregadas'],
    difEnt: ['Dif. Autorizadas - Entregadas', 'dif_autorizadas_entregadas']
  },
  requests: {
    regulares: ['Totales Regulares', 'total_regulares', 'totales_regulares', 'regulares'],
    excepciones: ['Totales Excepciones', 'total_excepciones', 'totales_excepciones', 'excepciones'],
    residentes: ['Totales Residentes', 'total_residentes', 'totales_residentes', 'residentes'],
    total: ['Total Solicitudes', 'total_solicitudes', 'total']
  },
  authorizations: {
    pedidos: ['Total Pedidos', 'total_pedidos'],
    autorizados: ['Total Autorizados', 'total_autorizados'],
    diferencia: ['Diferencia', 'diferencia'],
    regulares: ['Autorizados Regulares', 'autorizados_regulares'],
    excepciones: ['Autorizados Excepciones', 'autorizados_excepciones'],
    residentes: ['Autorizados Residentes', 'autorizados_residentes']
  },
  deliveries: {
    autorizados: ['Total Autorizados', 'total_autorizados'],
    entregas: ['Total Entregas', 'total_entregas'],
    diferencia: ['Diferencia', 'diferencia'],
    regulares: ['Entregas Regulares', 'entregas_regulares'],
    excepciones: ['Entregas Excepciones', 'entregas_excepciones'],
    residentes: ['Entregas Residentes', 'entregas_residentes']
  }
};

const pick = (item, keys) => {
  for (const key of keys) {
    const value = item?.[key];
    if (value !== undefined && value !== null) return Number(value) || 0;
  }
  return 0;
};

// Consolida por etiqueta de grupo para unificar solicitudes de residentes bajo el sector Residentes
const rows = computed(() => {
  const map = FIELDS[props.activeTab];
  if (!map || !Array.isArray(props.resumenData)) return [];

  const groupedMap = new Map();

  for (const item of props.resumenData) {
    const rawGrupo = item?.Grupo ?? item?.grupo ?? item?.nombre ?? item?.criterio;
    const label = formatGrupoLabel(rawGrupo, props.agrupamiento);

    if (!groupedMap.has(label)) {
      const baseRow = { grupo: label };
      for (const field of Object.keys(map)) {
        baseRow[field] = 0;
      }
      groupedMap.set(label, baseRow);
    }

    const current = groupedMap.get(label);
    for (const [field, keys] of Object.entries(map)) {
      current[field] += pick(item, keys);
    }
  }

  return Array.from(groupedMap.values());
});

// Prioriza los totales calculados en backend cuando están presentes y hace fallback a las filas visibles
const sums = computed(() => {
  const map = FIELDS[props.activeTab];
  if (props.totales && map) {
    const backendSums = {};
    for (const [field, keys] of Object.entries(map)) {
      backendSums[field] = pick(props.totales, keys);
    }
    return backendSums;
  }

  const acc = {};
  for (const row of rows.value) {
    for (const [key, value] of Object.entries(row)) {
      if (typeof value === 'number') acc[key] = (acc[key] || 0) + value;
    }
  }
  return acc;
});

const getDiferenciaColor = (diff) => {
  const val = Number(diff) || 0;
  if (val < 0) return 'text-red-400 light:text-red-600 font-bold bg-red-500/10 border border-red-500/20';
  if (val > 0) return 'text-amber-400 light:text-amber-600 font-bold bg-amber-500/10 border border-amber-500/20';
  return 'text-emerald-400 light:text-emerald-600 font-bold bg-emerald-500/10 border border-emerald-500/20';
};

const fmt = (n) => Number(n || 0).toLocaleString('es-AR');
const pct = (n, d) => (d > 0 ? `${((n / d) * 100).toLocaleString('es-AR', { maximumFractionDigits: 1 })} %` : '—');
const groupsHint = computed(() => `${rows.value.length} ${rows.value.length === 1 ? 'grupo' : 'grupos'}`);

const kpis = computed(() => {
  const s = sums.value;
  if (props.activeTab === 'comparison') {
    return [
      { label: 'Total Pedidas', value: fmt(s.pedidas), hint: `Reg: ${fmt(s.regulares)} · Exc: ${fmt(s.excepciones)} · Res: ${fmt(s.residentes)}`, icon: 'bi-clipboard-data' },
      { label: 'Total Autorizadas', value: fmt(s.autorizados), hint: `${pct(s.autorizados, s.pedidas)} de lo pedido`, icon: 'bi-check2-circle' },
      { label: 'Total Entregadas', value: fmt(s.entregas), hint: `${pct(s.entregas, s.autorizados)} de lo autorizado`, icon: 'bi-box-seam' },
      { label: 'Diferencias', value: `${fmt(s.difAut)} / ${fmt(s.difEnt)}`, hint: 'Ped–Aut / Aut–Ent', icon: 'bi-plus-slash-minus', valueClass: getDiferenciaColor((s.difAut || 0) + (s.difEnt || 0)) }
    ];
  }
  if (props.activeTab === 'requests') {
    return [
      { label: 'Total Solicitudes', value: fmt(s.total), hint: groupsHint.value, icon: 'bi-clipboard-data' },
      { label: 'Regulares', value: fmt(s.regulares), hint: `${pct(s.regulares, s.total)} del total`, icon: 'bi-people' },
      { label: 'Excepciones', value: fmt(s.excepciones), hint: `${pct(s.excepciones, s.total)} del total`, icon: 'bi-exclamation-triangle' },
      { label: 'Residentes', value: fmt(s.residentes), hint: `${pct(s.residentes, s.total)} del total`, icon: 'bi-hospital' }
    ];
  }
  if (props.activeTab === 'authorizations') {
    return [
      { label: 'Total Pedidos', value: fmt(s.pedidos), hint: groupsHint.value, icon: 'bi-cart' },
      { label: 'Total Autorizados', value: fmt(s.autorizados), hint: `${pct(s.autorizados, s.pedidos)} de los pedidos`, icon: 'bi-check2-circle' },
      { label: 'Diferencia', value: fmt(s.diferencia), hint: 'Suma de diferencias', icon: 'bi-plus-slash-minus', valueClass: getDiferenciaColor(s.diferencia) },
      { label: '% Autorizado', value: pct(s.autorizados, s.pedidos), hint: 'Autorizados sobre pedidos', icon: 'bi-percent' }
    ];
  }
  return [
    { label: 'Total Autorizados', value: fmt(s.autorizados), hint: groupsHint.value, icon: 'bi-check2-circle' },
    { label: 'Total Entregas', value: fmt(s.entregas), hint: `${pct(s.entregas, s.autorizados)} de lo autorizado`, icon: 'bi-box-seam' },
    { label: 'Diferencia', value: fmt(s.diferencia), hint: 'Suma de diferencias', icon: 'bi-plus-slash-minus', valueClass: getDiferenciaColor(s.diferencia) },
    { label: '% Cumplimiento', value: pct(s.entregas, s.autorizados), hint: 'Entregas sobre autorizados', icon: 'bi-percent' }
  ];
});

const cssVar = (name, fallback) =>
  typeof window === 'undefined' ? fallback : getComputedStyle(document.documentElement).getPropertyValue(name).trim() || fallback;

const colors = computed(() => {
  const isDark = theme.value === 'dark';
  const accent = cssVar('--accent', '#3bf4c7');
  return {
    isDark, accent,
    muted: cssVar('--text-muted', '#94a3b8'),
    subtle: cssVar('--text-secondary', '#cbd5e1'),
    strong: cssVar('--text-strong', '#ffffff'),
    border: cssVar('--border-color', '#164e4b'),
    surface: cssVar('--bg-primary', '#051614'),
    base: isDark ? '#64748b' : '#7b8f98',
    amber: isDark ? '#fbbf24' : '#d97706',
    types: [accent, isDark ? '#fbbf24' : '#d97706', isDark ? '#60a5fa' : '#6366f1']
  };
});

const reduceMotion = typeof window !== 'undefined' && !!window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;

const baseOptions = computed(() => {
  const c = colors.value;
  return {
    chart: {
      background: 'transparent', foreColor: c.muted, fontFamily: 'inherit', defaultLocale: 'es',
      locales: [{
        name: 'es',
        options: {
          months: ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'],
          shortMonths: ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic'],
          days: ['Domingo', 'Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado'],
          shortDays: ['Dom', 'Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb'],
        }
      }],
      toolbar: { show: false, tools: { download: true, selection: false, zoom: false, zoomin: false, zoomout: false, pan: false, reset: false } },
      animations: { enabled: !reduceMotion && rows.value.length <= 40, speed: 500, dynamicAnimation: { speed: 350 } }
    },
    grid: { borderColor: c.border, strokeDashArray: 3 },
    legend: { position: 'bottom', fontSize: '12px', labels: { colors: c.subtle }, markers: { size: 6, shape: 'circle' }, itemMargin: { horizontal: 10 } },
    tooltip: { theme: c.isDark ? 'dark' : 'light' }
  };
});

const isTimeGrouping = computed(() => ['dia', 'semana', 'mes'].includes(props.agrupamiento));
const showAreaChart = computed(() => isTimeGrouping.value && rows.value.length > 1);
const horizontal = computed(() => rows.value.length > 8);
const stacked = computed(() => props.activeTab === 'requests');

const barTitle = computed(() => {
  const suffix = isTimeGrouping.value ? ' — Evolución en el período' : ' por grupo';
  return {
    comparison: `Pedidas vs. autorizadas vs. entregadas${suffix}`,
    requests: `Solicitudes${suffix}`,
    authorizations: `Pedidos vs. autorizados${suffix}`,
    deliveries: `Autorizados vs. entregas${suffix}`
  }[props.activeTab];
});

const barSeries = computed(() => {
  const r = rows.value;
  if (props.activeTab === 'comparison') {
    return [
      { name: 'Pedidas', data: r.map((x) => x.pedidas) },
      { name: 'Autorizadas', data: r.map((x) => x.autorizados) },
      { name: 'Entregadas', data: r.map((x) => x.entregas) }
    ];
  }
  if (props.activeTab === 'requests') {
    return [
      { name: 'Regulares', data: r.map((x) => x.regulares) },
      { name: 'Excepciones', data: r.map((x) => x.excepciones) },
      { name: 'Residentes', data: r.map((x) => x.residentes) }
    ];
  }
  if (props.activeTab === 'authorizations') {
    return [{ name: 'Total Pedidos', data: r.map((x) => x.pedidos) }, { name: 'Total Autorizados', data: r.map((x) => x.autorizados) }];
  }
  return [{ name: 'Total Autorizados', data: r.map((x) => x.autorizados) }, { name: 'Total Entregas', data: r.map((x) => x.entregas) }];
});

const barHeight = computed(() => (horizontal.value ? Math.min(900, Math.max(340, rows.value.length * (stacked.value ? 34 : 52) + 90)) : 340));
const barKey = computed(() => `${props.activeTab}-${horizontal.value}`);
const intLabel = (v) => (typeof v === 'number' ? Math.round(v).toLocaleString('es-AR') : v);

const seriesColors = computed(() => {
  const c = colors.value;
  if (props.activeTab === 'comparison') return [c.base, c.amber, c.accent];
  if (props.activeTab === 'requests') return c.types;
  return [c.base, c.accent];
});

const barOptions = computed(() => {
  const c = colors.value, base = baseOptions.value, axisStyle = { colors: c.muted, fontSize: '11px' };
  return {
    ...base,
    chart: { ...base.chart, type: 'bar', stacked: stacked.value },
    colors: seriesColors.value,
    plotOptions: {
      bar: {
        horizontal: horizontal.value, borderRadius: 4, borderRadiusApplication: 'end', columnWidth: '60%', barHeight: '72%',
        dataLabels: { total: { enabled: stacked.value && rows.value.length <= 12, offsetX: horizontal.value ? 6 : 0, offsetY: horizontal.value ? 0 : -4, style: { color: c.strong, fontSize: '11px', fontWeight: 700 } } }
      }
    },
    dataLabels: { enabled: false },
    stroke: { show: true, width: 2, colors: ['transparent'] },
    fill: { opacity: 1 },
    xaxis: { categories: rows.value.map((x) => x.grupo), labels: { style: axisStyle, trim: true, rotate: horizontal.value ? 0 : -25, formatter: horizontal.value ? intLabel : undefined }, axisBorder: { color: c.border }, axisTicks: { color: c.border } },
    yaxis: { labels: { style: axisStyle, maxWidth: 160, formatter: horizontal.value ? undefined : intLabel }, forceNiceScale: true },
    tooltip: { ...base.tooltip, y: { formatter: (v) => fmt(v) } }
  };
});

const lineOptions = computed(() => {
  const c = colors.value, base = baseOptions.value, axisStyle = { colors: c.muted, fontSize: '11px' };
  return {
    ...base,
    chart: { ...base.chart, type: 'area' },
    colors: seriesColors.value,
    stroke: { curve: 'smooth', width: 3 },
    fill: {
      type: 'gradient',
      gradient: { shadeIntensity: 1, opacityFrom: 0.35, opacityTo: 0.05, stops: [0, 95, 100] }
    },
    markers: { size: 4, strokeWidth: 2, hover: { size: 6 } },
    dataLabels: { enabled: false },
    xaxis: {
      categories: rows.value.map((x) => x.grupo),
      labels: { style: axisStyle, trim: true, rotate: -25 },
      axisBorder: { color: c.border },
      axisTicks: { color: c.border }
    },
    yaxis: { labels: { style: axisStyle, formatter: intLabel }, forceNiceScale: true },
    tooltip: { ...base.tooltip, y: { formatter: (v) => fmt(v) } }
  };
});

const donutTitle = computed(() => ({
  comparison: 'Pedidas por tipo',
  requests: 'Solicitudes por tipo',
  authorizations: 'Autorizados por tipo',
  deliveries: 'Entregas por tipo'
}[props.activeTab]));

const donutSeries = computed(() => [sums.value.regulares || 0, sums.value.excepciones || 0, sums.value.residentes || 0]);
const donutTotal = computed(() => donutSeries.value.reduce((a, b) => a + b, 0));

const donutOptions = computed(() => {
  const c = colors.value, base = baseOptions.value, series = donutSeries.value;
  return {
    ...base,
    chart: { ...base.chart, type: 'donut', toolbar: { show: false } },
    labels: ['Regulares', 'Excepciones', 'Residentes'],
    colors: c.types,
    stroke: { width: 3, colors: [c.surface] },
    dataLabels: { enabled: false },
    plotOptions: {
      pie: {
        donut: {
          size: '70%',
          labels: {
            show: true,
            name: { show: true, color: c.muted, fontSize: '12px', offsetY: -4 },
            value: { show: true, color: c.strong, fontSize: '26px', fontWeight: 700, offsetY: 4, formatter: (v) => fmt(v) },
            total: { show: true, showAlways: true, label: 'Total', color: c.muted, fontSize: '12px', formatter: () => fmt(donutTotal.value) }
          }
        }
      }
    },
    legend: { ...base.legend, formatter: (name, opts) => `${name}: ${fmt(series[opts.seriesIndex])}` },
    tooltip: { ...base.tooltip, y: { formatter: (v) => fmt(v) } }
  };
});
</script>

<style scoped>
.row-enter-active { animation: rowIn 0.45s cubic-bezier(0.22, 1, 0.36, 1) backwards; animation-delay: calc(var(--i, 0) * 45ms); }
.card-enter-active, .anim-card { animation: cardIn 0.52s cubic-bezier(0.22, 1, 0.36, 1) backwards; animation-delay: calc(var(--i, 0) * 70ms); }
.row-leave-active, .card-leave-active { display: none; }

@keyframes rowIn { from { opacity: 0; transform: translateX(-16px); } to { opacity: 1; transform: translateX(0); } }
@keyframes cardIn { from { opacity: 0; transform: translateY(20px) scale(0.96); } to { opacity: 1; transform: translateY(0) scale(1); } }

:deep(.apexcharts-tooltip) { background: var(--bg-secondary) !important; border: 1px solid var(--border-color) !important; color: var(--text-main) !important; box-shadow: 0 8px 24px rgba(0, 0, 0, 0.18) !important; }
:deep(.apexcharts-tooltip-title) { background: var(--bg-primary) !important; border-bottom: 1px solid var(--border-color) !important; color: var(--text-main) !important; }
:deep(.apexcharts-menu) { background: var(--bg-secondary) !important; border: 1px solid var(--border-color) !important; color: var(--text-main) !important; }
:deep(.apexcharts-menu-item:hover) { background: var(--accent-soft) !important; }
:deep(.apexcharts-toolbar svg) { fill: var(--text-muted); }
:deep(.apexcharts-toolbar svg:hover) { fill: var(--accent); }
:deep(.apexcharts-legend-text) { color: var(--text-secondary) !important; }

@media (prefers-reduced-motion: reduce) {
  .row-enter-active, .card-enter-active, .anim-card { animation: none !important; }
}
</style>
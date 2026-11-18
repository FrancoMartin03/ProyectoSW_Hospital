<!-- src/modules/authorizations/AuthorizationsView.vue -->
<!-- Consulta de pedidos para autorizar: vista diaria o semanal, flechas a fechas con datos,
     calendario del mes, filtros, tabla (escritorio) o tarjetas (celular) y exportación CSV. -->
<template>
  <div class="p-4 md:p-6 space-y-6 text-hospital-text animate-fadeIn relative min-h-full">

    <!-- ENCABEZADO -->
    <header class="anim-rise bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-2xl shadow-xl p-5 flex flex-col lg:flex-row justify-between lg:items-center gap-4" style="--d: 0ms">
      <div>
        <h5 class="text-xl font-bold text-hospital-strong mb-1 tracking-tight">Autorización de Pedidos</h5>
        <p class="text-hospital-subtle text-sm m-0">Pedidos confirmados por los sectores para revisar y autorizar.</p>
      </div>
      <div class="flex flex-wrap items-center gap-2">
        <button
          type="button"
          class="btn-fx px-4 py-2 text-xs md:text-sm font-medium text-hospital-strong bg-hospital-primary border border-hospital-border rounded-xl hover:bg-hospital-border/50 hover:border-hospital-accent/50 flex items-center gap-2 cursor-pointer shadow-sm disabled:opacity-50 disabled:cursor-not-allowed"
          :disabled="exportando"
          title="Totales pedidos y autorizados por sector, con los filtros aplicados (sin el de estado)"
          @click="exportarTotales"
        >
          <i class="bi bi-filetype-csv text-hospital-accent"></i> Totales por sector
        </button>
        <button
          v-if="canExportAuthorizedMeals"
          type="button"
          class="btn-fx px-4 py-2 text-xs md:text-sm font-medium text-hospital-strong bg-hospital-primary border border-hospital-border rounded-xl hover:bg-hospital-border/50 hover:border-hospital-accent/50 flex items-center gap-2 cursor-pointer shadow-sm disabled:opacity-50 disabled:cursor-not-allowed"
          :disabled="exportando || exportandoComidas"
          title="Personas autorizadas en el período y con los filtros aplicados"
          @click="exportarPersonasAutorizadas"
        >
          <i class="bi bi-filetype-csv text-hospital-accent"></i>
          {{ exportandoComidas ? 'Exportando…' : 'Personas autorizadas' }}
        </button>
      </div>
    </header>

    <!-- AVISO DE ERROR -->
    <div v-if="aviso" class="flex items-start gap-2 rounded-xl border p-3 text-sm bg-red-950/80 light:bg-red-100 text-red-400 light:text-red-700 border-red-800 light:border-red-300" role="alert">
      <i class="bi bi-exclamation-triangle-fill mt-0.5"></i>
      <div>
        <p class="m-0 font-semibold">{{ aviso }}</p>
        <p v-for="(msg, campo) in erroresCampos" :key="campo" class="m-0 text-xs">{{ msg }}</p>
        <button v-if="reintentable" type="button" class="mt-2 px-3 py-1.5 text-xs font-medium rounded-xl bg-hospital-primary border border-hospital-border text-hospital-strong hover:bg-hospital-border/60 cursor-pointer flex items-center gap-1.5 disabled:opacity-50" :disabled="cargando" @click="cargar"><i class="bi bi-arrow-clockwise"></i> Reintentar</button>
      </div>
    </div>

    <div class="grid gap-6 lg:grid-cols-[300px_minmax(0,1fr)]">

      <!-- CALENDARIO -->
      <aside class="order-2 lg:order-1 space-y-4 min-w-0">
        <CalendarMonth v-model="fecha" :filtros="filtros" />
      </aside>

      <div class="order-1 lg:order-2 space-y-6 min-w-0">

        <!-- PERÍODO: día / semana y flechas -->
        <section class="anim-rise bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-2xl shadow-xl p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3" style="--d: 60ms">
          <div class="inline-flex rounded-xl border border-hospital-border overflow-hidden self-start">
            <button
              v-for="m in MODOS"
              :key="m.valor"
              type="button"
              class="px-4 py-2 text-xs font-bold transition-all cursor-pointer"
              :class="modo === m.valor ? 'bg-hospital-accent text-hospital-on-accent' : 'bg-hospital-primary text-hospital-strong hover:bg-hospital-border/50'"
              @click="modo = m.valor"
            >
              {{ m.texto }}
            </button>
          </div>

          <div class="flex items-center gap-2">
            <button
              type="button"
              class="page-btn px-3 py-1.5 text-xs font-medium rounded-xl bg-hospital-primary border border-hospital-border text-hospital-strong hover:bg-hospital-border/60 disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer"
              :disabled="!navegacion.anterior"
              :title="navegacion.anterior ? `Ir al ${formatoCorto(navegacion.anterior)}` : 'No hay pedidos anteriores'"
              @click="irA(navegacion.anterior)"
            >
              <i class="bi bi-chevron-left"></i>
            </button>
            <span class="text-sm font-semibold text-hospital-strong text-center min-w-36">{{ etiquetaPeriodo }}</span>
            <button
              type="button"
              class="page-btn px-3 py-1.5 text-xs font-medium rounded-xl bg-hospital-primary border border-hospital-border text-hospital-strong hover:bg-hospital-border/60 disabled:opacity-40 disabled:cursor-not-allowed cursor-pointer"
              :disabled="!navegacion.siguiente"
              :title="navegacion.siguiente ? `Ir al ${formatoCorto(navegacion.siguiente)}` : 'No hay pedidos posteriores'"
              @click="irA(navegacion.siguiente)"
            >
              <i class="bi bi-chevron-right"></i>
            </button>
            <button
              type="button"
              class="px-3 py-1.5 text-xs font-medium rounded-xl bg-hospital-primary border border-hospital-border text-hospital-accent hover:bg-hospital-border/60 cursor-pointer"
              @click="fecha = hoyIso()"
            >
              Hoy
            </button>
          </div>
        </section>

        <!-- FILTROS -->
        <section class="anim-rise bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-2xl shadow-xl p-4" style="--d: 120ms">
          <div class="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-5 gap-3">
            <label class="space-y-1.5 block">
              <span class="block text-[11px] font-bold uppercase tracking-wider text-hospital-subtle"><i class="bi bi-hospital text-hospital-accent"></i> Sector</span>
              <select v-model="filtros.sector_id" :class="INPUT">
                <option value="">Todos los sectores</option>
                <option v-for="s in sectores" :key="s.sector_id" :value="s.sector_id">{{ s.nombre }}</option>
              </select>
            </label>
            <label class="space-y-1.5 block">
              <span class="block text-[11px] font-bold uppercase tracking-wider text-hospital-subtle"><i class="bi bi-clock-history text-hospital-accent"></i> Comida</span>
              <select v-model="filtros.tipo_comida" :class="INPUT">
                <option value="">Todas las comidas</option>
                <option v-for="c in TIPOS_COMIDA" :key="c" :value="c">{{ c }}</option>
              </select>
            </label>
            <label class="space-y-1.5 block">
              <span class="block text-[11px] font-bold uppercase tracking-wider text-hospital-subtle"><i class="bi bi-egg-fried text-hospital-accent"></i> Menú</span>
              <select v-model="filtros.tipo_menu" :class="INPUT">
                <option value="">Todos los menús</option>
                <option v-for="m in tiposMenu" :key="m.id" :value="m.nombre">{{ m.nombre }}</option>
              </select>
            </label>
            <label class="space-y-1.5 block">
              <span class="block text-[11px] font-bold uppercase tracking-wider text-hospital-subtle"><i class="bi bi-tag text-hospital-accent"></i> Condición</span>
              <select v-model="filtros.condicion" :class="INPUT">
                <option value="">Regulares y excepciones</option>
                <option value="Regular">Regular</option>
                <option value="Excepción">Excepción</option>
              </select>
            </label>
            <label class="space-y-1.5 block">
              <span class="block text-[11px] font-bold uppercase tracking-wider text-hospital-subtle"><i class="bi bi-flag text-hospital-accent"></i> Estado</span>
              <select v-model="filtros.estado" :class="INPUT">
                <option value="">Todos los estados</option>
                <option value="Confirmado">Confirmado</option>
                <option value="Autorizado">Autorizado</option>
                <option value="Rechazado">Rechazado</option>
              </select>
            </label>
          </div>
          <div class="flex justify-end mt-3">
            <button type="button" class="px-3 py-1.5 text-xs font-medium rounded-xl bg-hospital-primary border border-hospital-border text-hospital-strong hover:bg-hospital-border/60 cursor-pointer flex items-center gap-1.5" @click="limpiarFiltros">
              <i class="bi bi-x-circle"></i> Limpiar filtros
            </button>
          </div>
        </section>

        <!-- LISTADO -->
        <section class="anim-rise bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-2xl shadow-xl overflow-hidden" style="--d: 180ms">

          <div v-if="cargando" class="flex justify-center py-10">
            <div class="w-8 h-8 border-3 border-hospital-accent border-t-transparent rounded-full animate-spin"></div>
          </div>

          <template v-else>
            <!-- TABLA (escritorio) -->
            <div class="hidden md:block overflow-x-auto">
              <table class="w-full text-left border-collapse">
                <thead>
                  <tr class="bg-hospital-primary/80 text-xs uppercase tracking-wider text-hospital-accent border-b border-hospital-border">
                    <th class="py-3.5 px-4 pl-6 font-bold">Fecha</th>
                    <th class="py-3.5 px-4 font-bold">Sector</th>
                    <th class="py-3.5 px-4 font-bold">Estado</th>
                    <th class="py-3.5 px-4 font-bold text-right">Pedidas</th>
                    <th class="py-3.5 px-4 font-bold text-right">Autorizadas</th>
                    <th class="py-3.5 px-4 pr-6 font-bold text-right">Detalle</th>
                  </tr>
                </thead>
                <tbody class="divide-y divide-hospital-border/40 text-sm">
                  <tr
                    v-for="p in pedidos"
                    :key="p.pedido_id"
                    class="row-fx hover:bg-hospital-accent/5 transition-all duration-150 cursor-pointer group"
                    :class="{ 'confirmado': p.estado === 'Confirmado' }"
                    @click="abrir(p)"
                  >
                    <td class="py-3.5 px-4 pl-6 font-mono font-bold text-hospital-strong">
                      <router-link :to="{ name: 'authorization-detail', params: { id: p.pedido_id } }" class="text-inherit no-underline hover:underline" @click.stop>{{ formatoCorto(p.fecha) }}</router-link>
                    </td>
                    <td class="py-3.5 px-4 font-semibold text-hospital-strong">{{ p.sector.nombre }}</td>
                    <td class="py-3.5 px-4"><EstadoBadge :estado="p.estado" /></td>
                    <td class="py-3.5 px-4 text-right">
                      <span class="font-bold text-hospital-strong">{{ p.totales.pedidas.total }}</span>
                      <span class="block text-[11px] text-hospital-muted">{{ detalleCondicion(p.totales.pedidas) }}</span>
                    </td>
                    <td class="py-3.5 px-4 text-right">
                      <span class="font-bold text-hospital-strong">{{ p.totales.autorizadas.total }}</span>
                      <span class="block text-[11px] text-hospital-muted">{{ detalleCondicion(p.totales.autorizadas) }}</span>
                    </td>
                    <td class="py-3.5 px-4 pr-6 text-right">
                      <i class="bi bi-chevron-right text-hospital-accent"></i>
                    </td>
                  </tr>
                  <tr v-if="pedidos.length === 0">
                    <td colspan="6" class="text-center py-10 text-hospital-muted italic">No hay pedidos en este período con los filtros aplicados.</td>
                  </tr>
                </tbody>
              </table>
            </div>

            <!-- TARJETAS (celular) -->
            <div class="block md:hidden p-4 space-y-3">
              <div
                v-for="p in pedidos"
                :key="p.pedido_id"
                class="card-fx bg-hospital-primary border rounded-xl p-4 shadow-md space-y-2 cursor-pointer"
                :class="p.estado === 'Confirmado' ? 'border-amber-500/60 border-l-4' : 'border-hospital-border'"
                @click="abrir(p)"
              >
                <div class="flex justify-between items-start gap-2">
                  <div class="min-w-0">
                    <router-link :to="{ name: 'authorization-detail', params: { id: p.pedido_id } }" class="text-xs font-mono text-hospital-accent font-bold no-underline" @click.stop>{{ formatoCorto(p.fecha) }}</router-link>
                    <h4 class="text-hospital-strong font-bold text-base m-0 mt-0.5 truncate">{{ p.sector.nombre }}</h4>
                  </div>
                  <EstadoBadge :estado="p.estado" />
                </div>
                <div class="grid grid-cols-2 gap-2 text-xs pt-2 border-t border-hospital-border/60">
                  <div>
                    <span class="text-hospital-muted block">Pedidas</span>
                    <span class="text-hospital-strong font-bold">{{ p.totales.pedidas.total }}</span>
                  </div>
                  <div>
                    <span class="text-hospital-muted block">Autorizadas</span>
                    <span class="text-hospital-strong font-bold">{{ p.totales.autorizadas.total }}</span>
                  </div>
                </div>
              </div>
              <div v-if="pedidos.length === 0" class="text-center py-6 text-hospital-muted text-sm">
                No hay pedidos en este período con los filtros aplicados.
              </div>
            </div>
          </template>

          <!-- PAGINACIÓN -->
          <footer class="bg-hospital-primary/70 py-3.5 px-5 border-t border-hospital-border flex flex-col sm:flex-row justify-between items-center gap-3">
            <span class="text-xs text-hospital-muted">{{ paginacion.total }} pedido(s)</span>
            <nav v-if="paginacion.pages > 1" class="m-0 max-w-full overflow-x-auto">
              <ul class="flex items-center gap-1.5 m-0 list-none p-0">
                <li>
                  <button class="page-btn px-3 py-1.5 text-xs font-medium rounded-xl bg-hospital-primary border border-hospital-border text-hospital-strong hover:bg-hospital-border/60 disabled:opacity-40 cursor-pointer" :disabled="paginacion.current_page === 1" @click="page = paginacion.current_page - 1">
                    <i class="bi bi-chevron-left"></i>
                  </button>
                </li>
                <li v-for="n in paginacion.pages" :key="n">
                  <button
                    class="page-btn px-3 py-1.5 text-xs font-bold rounded-xl border cursor-pointer"
                    :class="n === paginacion.current_page ? 'bg-hospital-accent text-hospital-on-accent border-hospital-accent shadow-sm' : 'bg-hospital-primary border-hospital-border text-hospital-strong hover:bg-hospital-border/60'"
                    @click="page = n"
                  >
                    {{ n }}
                  </button>
                </li>
                <li>
                  <button class="page-btn px-3 py-1.5 text-xs font-medium rounded-xl bg-hospital-primary border border-hospital-border text-hospital-strong hover:bg-hospital-border/60 disabled:opacity-40 cursor-pointer" :disabled="paginacion.current_page === paginacion.pages" @click="page = paginacion.current_page + 1">
                    <i class="bi bi-chevron-right"></i>
                  </button>
                </li>
              </ul>
            </nav>
          </footer>
        </section>
      </div>
    </div>

    <ConfirmationModal
      :is-open="modal.abierto"
      :title="modal.titulo"
      :message="modal.mensaje"
      :is-error="true"
      @close="modal.abierto = false"
    />
  </div>
</template>

<script setup>
import { ref, reactive, computed, watch, onMounted } from 'vue';
import { storeToRefs } from 'pinia';
import { useRouter } from 'vue-router';
import { authorizationService } from '../../services/authorizationService';
import { sectorService } from '../../services/sectorService';
import { generalSettingsService } from '../../services/generalSettingsService';
import { useAuthStore } from '../../stores/authStore';
import { useAuthorizedMealsStore } from '../../stores/authorizedMealsStore';
import { useAuthorizationStore } from '../../stores/authorizationStore';
import { lunesDe, sumarDias, formatoCorto, hoyIso } from '../../utils/fechas';
import { leerError, esReintentable } from '../../utils/apiError';
import CalendarMonth from './CalendarMonth.vue';
import EstadoBadge from './EstadoBadge.vue';
import ConfirmationModal from '../summaries/ConfirmationModal.vue';

const INPUT = 'w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-3.5 py-2.5 focus:outline-none focus:border-hospital-accent focus:ring-2 focus:ring-hospital-accent/20 hover:border-hospital-accent/40 transition-all cursor-pointer shadow-inner';
const MODOS = [{ valor: 'dia', texto: 'Día' }, { valor: 'semana', texto: 'Semana' }];
const TIPOS_COMIDA = ['Desayuno', 'Almuerzo', 'Merienda', 'Cena'];
const POR_PAGINA = 25;

const router = useRouter();
const authStore = useAuthStore();
const authorizedMealsStore = useAuthorizedMealsStore();
const { exporting: exportandoComidas } = storeToRefs(authorizedMealsStore);
const store = useAuthorizationStore();
const { modo, fecha, filtros, page } = storeToRefs(store); // conservan la reactividad
const canExportAuthorizedMeals = computed(() =>
  authStore.hasPermission('authmeals_index') &&
  authStore.userRole === 'Servicio de Alimentación'
);

const pedidos = ref([]);
const paginacion = ref({ total: 0, pages: 1, current_page: 1 });
const navegacion = ref({ anterior: null, siguiente: null });
const sectores = ref([]);
const tiposMenu = ref([]);
const cargando = ref(false);
const exportando = ref(false);
const aviso = ref('');
const erroresCampos = ref({});
const reintentable = ref(false);
const modal = reactive({ abierto: false, titulo: '', mensaje: '' });

// Rango que se le pide a la API según el modo
const rango = computed(() => {
  if (modo.value === 'dia') return { desde: fecha.value, hasta: fecha.value };
  const lunes = lunesDe(fecha.value);
  return { desde: lunes, hasta: sumarDias(lunes, 6) };
});
const etiquetaPeriodo = computed(() =>
  modo.value === 'dia'
    ? formatoCorto(rango.value.desde)
    : `${formatoCorto(rango.value.desde)} – ${formatoCorto(rango.value.hasta)}`
);

function detalleCondicion(t) {
  const partes = [`${t.regulares} reg.`];
  if (t.excepciones) partes.push(`${t.excepciones} exc.`);
  if (t.sin_condicion) partes.push(`${t.sin_condicion} sin cond.`);
  return partes.join(' · ');
}

async function cargar() {
  cargando.value = true;
  aviso.value = '';
  erroresCampos.value = {};
  try {
    // Listado y fechas vecinas con datos son independientes: van en paralelo
    const [lista, fechas] = await Promise.all([
      authorizationService.getAuthorizations({
        ...filtros.value,
        fecha_desde: rango.value.desde,
        fecha_hasta: rango.value.hasta,
        page: page.value,
        per_page: POR_PAGINA
      }),
      authorizationService.dates({
        fecha_desde: rango.value.desde,
        fecha_hasta: rango.value.hasta,
        sector_id: filtros.value.sector_id,
        estado: filtros.value.estado
      })
    ]);
    pedidos.value = lista.authorizations;
    paginacion.value = { total: lista.total, pages: lista.pages, current_page: lista.current_page };
    navegacion.value = {
      anterior: fechas.fecha_anterior_con_datos,
      siguiente: fechas.fecha_siguiente_con_datos
    };
  } catch (err) {
    const e = leerError(err);
    aviso.value = e.mensaje;
    erroresCampos.value = e.campos;
    reintentable.value = esReintentable(err);
    pedidos.value = [];
  } finally {
    cargando.value = false;
  }
}

async function cargarCatalogos() {
  // Si alguno falla, el filtro queda solo con "Todos"; no bloquea el listado
  const [sec, menus] = await Promise.allSettled([
    sectorService.getSectors({ estado: 'todos' }),
    generalSettingsService.getMenuTypes()
  ]);
  if (sec.status === 'fulfilled') sectores.value = sec.value.sectores ?? [];
  if (menus.status === 'fulfilled') tiposMenu.value = menus.value ?? [];
}

// Si cambia el período o un filtro, vuelvo a la página 1 (y eso recarga);
// si ya estaba en la 1, recargo directo para no pedir dos veces.
watch([modo, fecha, filtros], () => {
  if (page.value !== 1) page.value = 1;
  else cargar();
}, { deep: true });
watch(page, cargar);

onMounted(() => {
  cargarCatalogos();
  cargar();
});

// Las flechas saltan a la fecha anterior/siguiente CON pedidos
function irA(nueva) {
  if (nueva) fecha.value = nueva;
}

function abrir(pedido) {
  router.push({ name: 'authorization-detail', params: { id: pedido.pedido_id } });
}

function limpiarFiltros() {
  filtros.value = { sector_id: '', tipo_comida: '', estado: '', tipo_menu: '', condicion: '' };
}

async function exportarTotales() {
  exportando.value = true;
  try {
    await authorizationService.downloadTotalesCsv(
      { ...filtros.value, fecha_desde: rango.value.desde, fecha_hasta: rango.value.hasta, agrupamiento: 'sector' },
      tiposMenu.value,
      `totales_por_sector_${rango.value.desde}_${rango.value.hasta}.csv`
    );
  } catch (err) {
    Object.assign(modal, { abierto: true, titulo: 'Error de Exportación', mensaje: leerError(err).mensaje });
  } finally {
    exportando.value = false;
  }
}

async function exportarPersonasAutorizadas() {
  if (!canExportAuthorizedMeals.value || exportandoComidas.value) return;

  await authorizedMealsStore.exportAuthorizedMealsCsv(
    {
      ...filtros.value,
      fecha_desde: rango.value.desde,
      fecha_hasta: rango.value.hasta,
      include_rejected: true,
    },
    `personas_autorizadas_${rango.value.desde}_${rango.value.hasta}.csv`
  );
  if (authorizedMealsStore.exportError) {
    Object.assign(modal, {
      abierto: true,
      titulo: 'Error de Exportación',
      mensaje: authorizedMealsStore.exportError,
    });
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

.btn-fx { transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), background-color 0.2s, border-color 0.2s; }
.btn-fx:hover:not(:disabled) { transform: translateY(-2px); }

/* Pedidos confirmados (falta autorizarlos) destacados */
.row-fx.confirmado td:first-child { box-shadow: inset 3px 0 0 #f59e0b; }
.row-fx.confirmado { background-color: color-mix(in srgb, #f59e0b 6%, transparent); }
.row-fx:not(.confirmado):hover td:first-child { box-shadow: inset 3px 0 0 var(--accent); }

.card-fx { transition: transform 0.2s ease, border-color 0.2s ease; }
.card-fx:active { transform: scale(0.98); }

.page-btn { transition: transform 0.2s ease; }
.page-btn:hover:not(:disabled) { transform: translateY(-2px); }

@media (prefers-reduced-motion: reduce) {
  .anim-rise, .animate-fadeIn { animation: none !important; }
  .btn-fx, .card-fx, .page-btn { transition: none; }
}
</style>

<!-- src/modules/authorizations/AuthorizationDetailView.vue -->
<!-- Detalle de un pedido: solicitudes por persona y comida, selección individual y masiva,
     vista previa de totales, autorización/corrección (con 409 → aviso y recarga) y rechazo.
     Qué se puede hacer lo decide la API con permisos_ui; el front solo obedece. -->
<template>
  <div class="p-4 md:p-6 space-y-6 text-hospital-text animate-fadeIn relative min-h-full">

    <router-link :to="{ name: 'authorizations' }" class="inline-flex items-center gap-1.5 text-xs font-medium text-hospital-accent no-underline hover:underline">
      <i class="bi bi-arrow-left"></i> Volver al listado
    </router-link>

    <!-- AVISO (error, conflicto o éxito) -->
    <div v-if="aviso.texto" class="flex items-start gap-2 rounded-xl border p-3 text-sm" :class="ESTILO_AVISO[aviso.tipo]" role="alert">
      <i class="bi mt-0.5" :class="ICONO_AVISO[aviso.tipo]"></i>
      <div>
        <p class="m-0 font-semibold">{{ aviso.texto }}</p>
        <p v-for="(msg, campo) in camposSinMotivo" :key="campo" class="m-0 text-xs">{{ msg }}</p>
        <button v-if="reintentable" type="button" :class="[BTN, 'mt-2']" :disabled="cargando" @click="aviso.texto = ''; cargar()"><i class="bi bi-arrow-clockwise"></i> Reintentar</button>
      </div>
    </div>

    <div v-if="cargando && !pedido" class="flex justify-center py-16">
      <div class="w-8 h-8 border-3 border-hospital-accent border-t-transparent rounded-full animate-spin"></div>
    </div>

    <template v-if="pedido">
      <!-- ENCABEZADO -->
      <header class="anim-rise bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-2xl shadow-xl p-5 flex flex-col sm:flex-row justify-between sm:items-start gap-3" style="--d: 0ms">
        <div class="min-w-0">
          <span class="text-xs font-mono text-hospital-accent font-bold">Pedido #{{ pedido.pedido_id }} · {{ formatoCorto(pedido.fecha) }}</span>
          <h5 class="text-xl font-bold text-hospital-strong mb-1 tracking-tight">{{ pedido.sector.nombre }}</h5>
          <p v-if="pedido.revision" class="text-hospital-subtle text-xs m-0">
            Revisado por {{ pedido.revision.usuario }} el {{ fechaHora(pedido.revision.fechahora) }}
          </p>
          <p v-if="pedido.motivo_rechazo" class="text-xs m-0 mt-1 text-red-400 light:text-red-600">
            <i class="bi bi-chat-left-text"></i> Motivo del rechazo: {{ pedido.motivo_rechazo }}
          </p>
        </div>
        <EstadoBadge :estado="pedido.estado" class="self-start" />
      </header>

      <!-- SOLO LECTURA -->
      <div v-if="ui.solo_lectura" class="flex items-center gap-2 rounded-xl border border-hospital-border bg-hospital-primary/70 p-3 text-sm text-hospital-subtle">
        <i class="bi bi-lock-fill text-hospital-accent"></i>
        {{ MOTIVOS_BLOQUEO[ui.motivo_bloqueo] ?? 'El pedido es de solo lectura.' }}
      </div>

      <!-- SELECCIÓN MASIVA -->
      <section v-if="ui.puede_autorizar" class="anim-rise bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-2xl shadow-xl p-4 space-y-2" style="--d: 60ms">
        <span class="block text-[11px] font-bold uppercase tracking-wider text-hospital-subtle">Selección rápida</span>
        <div class="flex flex-wrap gap-2">
          <button type="button" :class="BTN" :disabled="enviando" @click="todas"><i class="bi bi-check2-all"></i> Todas</button>
          <button type="button" :class="BTN" :disabled="enviando" @click="soloRegulares"><i class="bi bi-person-check"></i> Solo regulares</button>
          <button type="button" :class="BTN" :disabled="enviando" @click="ninguna"><i class="bi bi-x-lg"></i> Ninguna</button>
          <button v-for="c in comidas" :key="c" type="button" :class="BTN" :disabled="enviando" @click="agregarComida(c)">
            <i class="bi bi-plus-lg"></i> {{ c }}
          </button>
        </div>
      </section>

      <!-- SOLICITUDES -->
      <section class="anim-rise bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-2xl shadow-xl overflow-hidden" style="--d: 120ms">
        <!-- tabla (escritorio) -->
        <div class="hidden md:block overflow-x-auto">
          <table class="w-full text-left border-collapse">
            <thead>
              <tr class="bg-hospital-primary/80 text-xs uppercase tracking-wider text-hospital-accent border-b border-hospital-border">
                <th class="py-3.5 px-4 pl-6 font-bold w-12">Aut.</th>
                <th class="py-3.5 px-4 font-bold">Persona</th>
                <th class="py-3.5 px-4 font-bold">DNI</th>
                <th class="py-3.5 px-4 font-bold">Comida</th>
                <th class="py-3.5 px-4 font-bold">Menú</th>
                <th class="py-3.5 px-4 font-bold">Condición</th>
                <th class="py-3.5 px-4 pr-6 font-bold">Estado</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-hospital-border/40 text-sm">
              <tr
                v-for="s in pedido.solicitudes"
                :key="s.solicitud_id"
                class="transition-all duration-150"
                :class="[ui.puede_autorizar ? 'cursor-pointer hover:bg-hospital-accent/5' : '', seleccion.has(s.solicitud_id) ? 'bg-hospital-accent/5' : '']"
                @click="ui.puede_autorizar && !enviando && alternar(s)"
              >
                <td class="py-3 px-4 pl-6" @click.stop>
                  <input
                    type="checkbox"
                    class="w-4 h-4 accent-(--accent) cursor-pointer disabled:cursor-not-allowed"
                    :checked="seleccion.has(s.solicitud_id)"
                    :disabled="!ui.puede_autorizar || enviando"
                    :aria-label="`Autorizar ${s.persona.nombre_completo}, ${s.tipo_comida}`"
                    @change="alternar(s)"
                  />
                </td>
                <td class="py-3 px-4 font-semibold text-hospital-strong">{{ s.persona.nombre_completo }}</td>
                <td class="py-3 px-4 font-mono text-hospital-subtle">{{ s.persona.dni }}</td>
                <td class="py-3 px-4 text-hospital-subtle">{{ s.tipo_comida }}</td>
                <td class="py-3 px-4 text-hospital-subtle">{{ s.tipo_menu }}</td>
                <td class="py-3 px-4">
                  <span class="text-xs font-semibold" :class="s.condicion === 'Excepción' ? 'text-amber-400 light:text-amber-700' : 'text-hospital-subtle'">{{ s.condicion ?? '—' }}</span>
                </td>
                <td class="py-3 px-4 pr-6"><EstadoBadge :estado="s.entregada ? 'Entregada' : s.estado" /></td>
              </tr>
              <tr v-if="pedido.solicitudes.length === 0">
                <td colspan="7" class="text-center py-10 text-hospital-muted italic">El pedido no tiene solicitudes.</td>
              </tr>
            </tbody>
          </table>
        </div>

        <!-- tarjetas (celular) -->
        <div class="block md:hidden p-4 space-y-3">
          <label
            v-for="s in pedido.solicitudes"
            :key="s.solicitud_id"
            class="flex items-start gap-3 bg-hospital-primary border rounded-xl p-3 shadow-md"
            :class="seleccion.has(s.solicitud_id) ? 'border-hospital-accent/60' : 'border-hospital-border'"
          >
            <input
              type="checkbox"
              class="w-5 h-5 mt-0.5 shrink-0 accent-(--accent)"
              :checked="seleccion.has(s.solicitud_id)"
              :disabled="!ui.puede_autorizar || enviando"
              @change="alternar(s)"
            />
            <div class="min-w-0 flex-1 space-y-1">
              <div class="flex justify-between gap-2">
                <span class="font-bold text-hospital-strong truncate">{{ s.persona.nombre_completo }}</span>
                <EstadoBadge :estado="s.entregada ? 'Entregada' : s.estado" />
              </div>
              <p class="text-xs text-hospital-subtle m-0">
                DNI {{ s.persona.dni }} · {{ s.tipo_comida }} · {{ s.tipo_menu }} · {{ s.condicion ?? '—' }}
              </p>
            </div>
          </label>
        </div>
      </section>

      <!-- VISTA PREVIA DE TOTALES -->
      <section class="anim-rise bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-2xl shadow-xl overflow-hidden" style="--d: 180ms">
        <div class="px-5 py-3 border-b border-hospital-border flex flex-wrap justify-between gap-2">
          <h6 class="text-sm font-bold text-hospital-strong m-0">{{ ui.puede_autorizar ? 'Vista previa de totales' : 'Totales' }}</h6>
          <span class="text-xs text-hospital-subtle">
            {{ seleccion.size }} de {{ pedido.solicitudes.length }} {{ ui.puede_autorizar ? 'quedarían autorizadas' : 'autorizadas' }}
          </span>
        </div>
        <div class="overflow-x-auto">
          <table class="w-full text-sm">
            <thead>
              <tr class="text-xs uppercase tracking-wider text-hospital-accent bg-hospital-primary/60">
                <th class="text-left py-2.5 px-5 font-bold">Comida</th>
                <th class="text-left py-2.5 px-4 font-bold">Menú</th>
                <th class="text-right py-2.5 px-4 font-bold">Pedidas</th>
                <th class="text-right py-2.5 px-5 font-bold">{{ ui.puede_autorizar ? 'Quedarían aut.' : 'Autorizadas' }}</th>
              </tr>
            </thead>
            <tbody class="divide-y divide-hospital-border/40">
              <tr v-for="t in previa" :key="t.comida + t.menu">
                <td class="py-2 px-5 text-hospital-strong">{{ t.comida }}</td>
                <td class="py-2 px-4 text-hospital-subtle">{{ t.menu }}</td>
                <td class="py-2 px-4 text-right font-semibold text-hospital-strong">{{ t.pedidas }}</td>
                <td class="py-2 px-5 text-right font-bold" :class="t.autorizadas < t.pedidas ? 'text-amber-400 light:text-amber-700' : 'text-hospital-accent'">{{ t.autorizadas }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <!-- MOTIVO Y ACCIONES -->
      <section v-if="ui.puede_autorizar" class="anim-rise bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-2xl shadow-xl p-5 space-y-3" style="--d: 240ms">
        <label class="block space-y-1.5">
          <span class="block text-[11px] font-bold uppercase tracking-wider text-hospital-subtle">
            Motivo
            <span v-if="sinNinguna" class="normal-case text-red-400 light:text-red-600">(obligatorio: sin solicitudes autorizadas el pedido queda rechazado)</span>
            <span v-else class="normal-case text-hospital-muted">(opcional)</span>
          </span>
          <textarea
            v-model="motivo"
            maxlength="255"
            rows="2"
            :disabled="enviando"
            class="w-full bg-hospital-primary border text-hospital-strong text-sm rounded-xl px-3.5 py-2.5 focus:outline-none focus:ring-2 focus:ring-hospital-accent/20 transition-all shadow-inner"
            :class="erroresCampos.motivo ? 'border-red-500' : 'border-hospital-border focus:border-hospital-accent'"
          ></textarea>
        </label>
        <div class="flex justify-between text-xs">
          <span class="text-red-400 light:text-red-600">{{ erroresCampos.motivo }}</span>
          <span class="text-hospital-muted">{{ motivo.length }}/255</span>
        </div>

        <div class="flex flex-col sm:flex-row gap-2 sm:justify-end">
          <button
            v-if="ui.puede_rechazar"
            type="button"
            class="px-4 py-2.5 text-sm font-semibold rounded-xl text-red-400 light:text-red-600 bg-hospital-primary border border-red-900/50 light:border-red-300 hover:bg-red-950/40 light:hover:bg-red-50 transition-all cursor-pointer flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
            :disabled="enviando"
            @click="rechazoAbierto = true"
          >
            <i class="bi bi-x-octagon"></i> Rechazar pedido
          </button>
          <button
            type="button"
            class="btn-shine relative overflow-hidden px-5 py-2.5 text-sm font-semibold text-hospital-on-accent bg-hospital-accent rounded-xl hover:bg-hospital-accent-hover transition-all cursor-pointer shadow-md flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
            :disabled="enviando"
            @click="pedirConfirmacion"
          >
            <span v-if="enviando" class="w-4 h-4 border-2 border-current border-t-transparent rounded-full animate-spin"></span>
            <i v-else class="bi bi-check2-circle"></i>
            {{ enviando ? 'Enviando…' : (pedido.estado === 'Autorizado' ? 'Guardar corrección' : 'Confirmar autorización') }}
          </button>
        </div>
      </section>
    </template>

    <ConfirmDialog
      :is-open="confirmacionAbierta"
      :title="sinNinguna ? '¿Rechazar el pedido?' : '¿Confirmar autorización?'"
      :message="textoConfirmacion"
      :confirm-text="sinNinguna ? 'Sí, rechazar' : 'Confirmar'"
      :danger="sinNinguna"
      @cancel="confirmacionAbierta = false"
      @confirm="enviar"
    />

    <RejectModal
      v-if="pedido"
      :is-open="rechazoAbierto"
      :pedido="pedido"
      @cerrar="rechazoAbierto = false"
      @rechazado="alRechazar"
      @error="alFallarRechazo"
    />

    <ConfirmationModal
      :is-open="exito.abierto"
      :title="exito.titulo"
      :message="exito.mensaje"
      @close="exito.abierto = false"
    />
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue';
import { authorizationService } from '../../services/authorizationService';
import { leerError, esReintentable } from '../../utils/apiError';
import { formatoCorto } from '../../utils/fechas';
import EstadoBadge from './EstadoBadge.vue';
import RejectModal from './RejectModal.vue';
import ConfirmDialog from '../../components/common/ConfirmDialog.vue';
import ConfirmationModal from '../summaries/ConfirmationModal.vue';

const props = defineProps({ id: { type: Number, required: true } });

const BTN = 'px-3 py-1.5 text-xs font-medium rounded-xl bg-hospital-primary border border-hospital-border text-hospital-strong hover:bg-hospital-border/60 hover:border-hospital-accent/50 transition-all cursor-pointer flex items-center gap-1.5 disabled:opacity-50';
const ESTILO_AVISO = {
  error: 'bg-red-950/80 light:bg-red-100 text-red-400 light:text-red-700 border-red-800 light:border-red-300',
  conflicto: 'bg-amber-950/80 light:bg-amber-100 text-amber-400 light:text-amber-700 border-amber-700 light:border-amber-300'
};
const ICONO_AVISO = { error: 'bi-exclamation-triangle-fill', conflicto: 'bi-arrow-repeat' };
const MOTIVOS_BLOQUEO = {
  dia_anterior: 'El pedido es de un día anterior: solo lectura.',
  rechazado: 'El pedido fue rechazado: solo lectura.',
  entregas_registradas: 'El pedido ya tiene comidas entregadas: no se puede corregir.'
};

const pedido = ref(null);
const seleccion = ref(new Set()); // ids de las solicitudes marcadas como autorizadas
const motivo = ref('');
const cargando = ref(false);
const enviando = ref(false);
const aviso = ref({ tipo: '', texto: '' });
const erroresCampos = ref({});
const reintentable = ref(false);
const confirmacionAbierta = ref(false);
const rechazoAbierto = ref(false);
const exito = reactive({ abierto: false, titulo: '', mensaje: '' });

const ui = computed(() => pedido.value?.permisos_ui ?? {});
const solicitudes = computed(() => pedido.value?.solicitudes ?? []);
const comidas = computed(() => [...new Set(solicitudes.value.map((s) => s.tipo_comida))]);
const sinNinguna = computed(() => seleccion.value.size === 0);
// el error de motivo se muestra debajo del campo; el resto, en el aviso
const camposSinMotivo = computed(() => {
  const { motivo: _m, ...resto } = erroresCampos.value; // eslint-disable-line no-unused-vars
  return resto;
});

function fechaHora(iso) {
  return new Date(iso).toLocaleString('es-AR', { day: '2-digit', month: '2-digit', year: 'numeric', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).replace(',', '');
}

// Arma la selección inicial con lo que la API dice que ya está autorizado
function aplicarDetalle(detalle) {
  pedido.value = detalle;
  seleccion.value = new Set(detalle.solicitudes.filter((s) => s.autorizada).map((s) => s.solicitud_id));
  motivo.value = '';
}

async function cargar() {
  cargando.value = true;
  reintentable.value = false;
  try {
    aplicarDetalle(await authorizationService.getAuthorizationDetail(props.id));
  } catch (err) {
    aviso.value = { tipo: 'error', texto: leerError(err).mensaje };
    reintentable.value = esReintentable(err);
  } finally {
    cargando.value = false;
  }
}
onMounted(cargar);

// ---------- Selección (siempre un Set nuevo, así Vue detecta el cambio) ----------
function alternar(s) {
  const nueva = new Set(seleccion.value);
  if (nueva.has(s.solicitud_id)) nueva.delete(s.solicitud_id);
  else nueva.add(s.solicitud_id);
  seleccion.value = nueva;
}
function marcar(filtro) {
  seleccion.value = new Set(solicitudes.value.filter(filtro).map((s) => s.solicitud_id));
}
const todas = () => marcar(() => true);
const ninguna = () => marcar(() => false);
const soloRegulares = () => marcar((s) => s.condicion === 'Regular');
function agregarComida(comida) { // suma una comida entera a lo que ya está marcado
  const nueva = new Set(seleccion.value);
  solicitudes.value.filter((s) => s.tipo_comida === comida).forEach((s) => nueva.add(s.solicitud_id));
  seleccion.value = nueva;
}

// ---------- Vista previa: pedidas vs. las que quedarían autorizadas ----------
// Se calcula en el navegador con las solicitudes de ESTE pedido, que ya están en pantalla.
const previa = computed(() => {
  const t = {};
  for (const s of solicitudes.value) {
    const k = `${s.tipo_comida}|${s.tipo_menu}`;
    t[k] ??= { comida: s.tipo_comida, menu: s.tipo_menu, pedidas: 0, autorizadas: 0 };
    t[k].pedidas++;
    if (seleccion.value.has(s.solicitud_id)) t[k].autorizadas++;
  }
  return Object.values(t);
});

const textoConfirmacion = computed(() =>
  sinNinguna.value
    ? 'No marcaste ninguna solicitud: el pedido quedará RECHAZADO y no se puede deshacer.'
    : `Se van a autorizar ${seleccion.value.size} de ${solicitudes.value.length} solicitudes.`
);

// ---------- Confirmar ----------
function pedirConfirmacion() {
  erroresCampos.value = {};
  aviso.value = { tipo: '', texto: '' };
  if (sinNinguna.value && !motivo.value.trim()) {
    erroresCampos.value = { motivo: 'Si no autorizás ninguna solicitud, el motivo es obligatorio.' };
    return;
  }
  confirmacionAbierta.value = true;
}

async function enviar() {
  confirmacionAbierta.value = false;
  const quedaRechazado = sinNinguna.value;
  const payload = {
    ultima_modificacion: pedido.value.ultima_modificacion, // la versión que estoy viendo
    decisiones: solicitudes.value.map((s) => ({
      solicitud_id: s.solicitud_id,
      autorizada: seleccion.value.has(s.solicitud_id)
    })),
    ...(motivo.value.trim() && { motivo: motivo.value.trim() })
  };

  enviando.value = true; // deshabilita los botones: evita el doble envío
  try {
    aplicarDetalle(await authorizationService.authorizeRequest(props.id, payload));
    Object.assign(exito, quedaRechazado
      ? { abierto: true, titulo: 'Pedido rechazado', mensaje: 'Ninguna solicitud quedó autorizada y el pedido pasó a Rechazado.' }
      : { abierto: true, titulo: '¡Autorización registrada!', mensaje: `Quedaron ${seleccion.value.size} de ${solicitudes.value.length} solicitudes autorizadas.` });
  } catch (err) {
    await manejarError(err);
  } finally {
    enviando.value = false;
  }
}

async function manejarError(err) {
  const e = leerError(err);
  if (e.status === 409) {
    // otro usuario cambió el pedido (o ya no se puede editar): muestro la versión actual
    aviso.value = { tipo: 'conflicto', texto: `${e.mensaje} Se recargó el pedido con los datos actuales.` };
    erroresCampos.value = {};
    await cargar();
    return;
  }
  aviso.value = { tipo: 'error', texto: e.mensaje };
  erroresCampos.value = e.campos;
}

// ---------- Rechazo ----------
async function alRechazar() {
  rechazoAbierto.value = false;
  await cargar();
  Object.assign(exito, { abierto: true, titulo: 'Pedido rechazado', mensaje: 'El rechazo quedó registrado con su motivo.' });
}
async function alFallarRechazo(e) {
  rechazoAbierto.value = false;
  aviso.value = { tipo: 'conflicto', texto: `${e.mensaje} Se recargó el pedido con los datos actuales.` };
  await cargar();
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

<template>
  <div class="p-4 md:p-6 space-y-6 text-hospital-text">
    <header class="bg-hospital-secondary border border-hospital-border rounded-2xl shadow-xl p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div>
        <h1 class="text-xl font-bold text-hospital-strong mb-1">Listado de Cupos</h1>
        <p class="text-hospital-subtle text-sm m-0">
          {{ esJefe ? 'Consulta los cupos asignados a tu sector.' : 'Consulta los cupos por sector y tipo de comida.' }}
        </p>
      </div>
      <div class="flex flex-wrap gap-3">
        <button v-if="puedeListar && puedeCrear" type="button" @click="abrirFormulario()"
          :disabled="quotaStore.loading || cargandoSectores || (puedeElegirSector && errorSectores)"
          class="btn-fx btn-shine relative overflow-hidden px-4 py-2 text-sm font-semibold rounded-xl bg-hospital-accent text-hospital-on-accent cursor-pointer hover:bg-hospital-accent-hover shadow-md hover:shadow-hospital-accent/30 active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed">
          <i class="bi bi-plus-lg mr-1" aria-hidden="true"></i> Crear cupo
        </button>
        <button v-if="puedeListar" type="button" :disabled="quotaStore.loading || cargandoSectores"
          class="btn-fx btn-shine relative overflow-hidden px-4 py-2 text-sm font-semibold border border-hospital-border rounded-xl text-hospital-accent bg-hospital-primary/60 hover:bg-hospital-soft hover:border-hospital-accent/50 cursor-pointer active:scale-95 disabled:opacity-50 disabled:cursor-not-allowed"
          @click="recargar">
          <i class="bi bi-arrow-clockwise mr-1" aria-hidden="true"></i> Actualizar
        </button>
      </div>
    </header>

    <p v-if="!puedeListar" role="alert" class="p-4 rounded-xl border border-hospital-border bg-hospital-secondary">
      No tenés permisos para consultar los cupos.
    </p>

    <template v-else>
      <QuotaFilters :filters="filters" :sectors="sectores" :meals="comidas" :show-sector="puedeElegirSector"
        :loading="quotaStore.loading" :loading-sectors="cargandoSectores"
        @update:filters="actualizarFiltros" @filter="aplicarFiltros" @reset="limpiarFiltros" />

      <div v-if="errorSectores" role="status" class="p-4 rounded-xl bg-hospital-secondary border border-hospital-border text-sm flex flex-wrap items-center justify-between gap-2">
        <span>No pudimos cargar los nombres de los sectores.</span>
        <button type="button" class="text-hospital-accent underline cursor-pointer" :disabled="cargandoSectores" @click="cargarSectores">
          Reintentar
        </button>
      </div>

      <QuotaTable
        :items="quotaStore.quotaList"
        :loading="quotaStore.loading"
        :error="quotaStore.error"
        :total="total"
        :current-page="quotaStore.currentPage"
        :total-pages="quotaStore.totalPages"
        :per-page="quotaStore.perPage"
        :can-edit="puedeEditar"
        :can-delete="puedeEliminar"
        :disable-edit="cargandoSectores || (puedeElegirSector && errorSectores)"
        :deleting="eliminando"
        :sector-name="nombreSector"
        @retry="cargarCupos"
        @edit="abrirFormulario"
        @delete="abrirConfirmacion"
        @update:per-page="handlePerPageChange"
        @page-change="cambiarPagina"
      />
    </template>

    <QuotaModal :is-open="formularioAbierto" :quota="cupoSeleccionado" :sectors="sectores" :meals="comidas"
      :use-sector-catalog="puedeElegirSector" :saving="guardando" :errors="erroresCampos"
      @close="cerrarFormulario" @save="guardarCupo" />
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue';
import { useQuotaStore } from '../../stores/quotaStore';
import { useAuthStore } from '../../stores/authStore';
import { sectorService } from '../../services/sectorService';
import { quotaService } from '../../services/quotaService';
import QuotaModal from './QuotaModal.vue';
import QuotaFilters from './QuotaFilters.vue';
import QuotaTable from './QuotaTable.vue';
import { useAvisos } from '../../stores/avisosStore';

const quotaStore = useQuotaStore();
const authStore = useAuthStore();
const puedeListar = computed(() => authStore.hasPermission('quota_index'));
const puedeCrear = computed(() => authStore.hasPermission('quota_new'));
const puedeEditar = computed(() => authStore.hasPermission('quota_update'));
const esJefe = computed(() => authStore.userRole === 'Jefe de Servicio');
const puedeElegirSector = computed(() => !esJefe.value && authStore.hasPermission('sector_index'));
const puedeEliminar = computed(() => authStore.hasPermission('quota_destroy'));

const comidas = ['Desayuno', 'Almuerzo', 'Merienda', 'Cena'];
const filters = reactive({ sector_id: '', tipo_comida: '', sort: 'asc' });
const sectores = ref([]);
const total = ref(0);
const cargandoSectores = ref(false);
const errorSectores = ref(false);
const formularioAbierto = ref(false);
const cupoSeleccionado = ref(null);
const guardando = ref(false);
const erroresCampos = ref({});
const cupoAEliminar = ref(null);
const eliminando = ref(false);
const avisos = useAvisos();

function abrirFormulario(cupo = null) {
  if (cupo ? !puedeEditar.value : !puedeCrear.value) return;
  cupoSeleccionado.value = cupo;
  erroresCampos.value = {};
  formularioAbierto.value = true;
}

function cerrarFormulario() {
  if (guardando.value) return;
  formularioAbierto.value = false;
  cupoSeleccionado.value = null;
  erroresCampos.value = {};
}

async function guardarCupo(datos) {
  if (guardando.value) return;
  const editando = cupoSeleccionado.value !== null;
  if (editando ? !puedeEditar.value : !puedeCrear.value) return;

  guardando.value = true;
  erroresCampos.value = {};
  try {
    if (editando) {
      await quotaService.updateQuota(cupoSeleccionado.value.id, datos);
    } else {
      await quotaService.createQuota(datos);
    }
  } catch (error) {
    const dataError = error?.response?.data;
    avisos.error(dataError?.error || dataError?.message || 'No pudimos guardar el cupo. Intentá nuevamente.');
    erroresCampos.value = dataError?.campos || {};
    return;
  } finally {
    guardando.value = false;
  }

  formularioAbierto.value = false;
  cupoSeleccionado.value = null;
  avisos.exito(editando ? 'Cupo actualizado correctamente.' : 'Cupo creado correctamente.');
  await cargarCupos();
}

async function cargarSectores() {
  if (!puedeElegirSector.value) return;
  cargandoSectores.value = true;
  errorSectores.value = false;
  try {
    const lista = [];
    let page = 1;
    let pages = 1;
    do {
      const data = await sectorService.getSectors({ estado: 'todos', page, per_page: 25 });
      lista.push(...data.sectores);
      pages = data.pages;
      page += 1;
    } while (page <= pages);
    sectores.value = lista;
  } catch {
    errorSectores.value = true;
  } finally {
    cargandoSectores.value = false;
  }
}

function nombreSector(id) {
  const sector = sectores.value.find((item) => item.sector_id === id);
  if (sector) return sector.nombre;
  if (esJefe.value) {
    const propio = authStore.userSector;
    const nombre = typeof propio === 'string' ? propio : propio?.nombre;
    if (nombre && nombre !== 'Sin asignar') return nombre;
  }
  return `Sector #${id}`;
}

async function cargarCupos() {
  try {
    let data = await quotaStore.fetchQuotas({ ...filters });
    if (quotaStore.currentPage > quotaStore.totalPages) {
      quotaStore.setPage(quotaStore.totalPages);
      data = await quotaStore.fetchQuotas({ ...filters });
    }
    total.value = data.total;
  } catch {
    // El store ya guardó el mensaje que muestra el panel de error.
  }
}

function actualizarFiltros(nuevosFiltros) {
  Object.assign(filters, nuevosFiltros);
}

function aplicarFiltros() {
  quotaStore.currentPage = 1;
  return cargarCupos();
}

function handlePerPageChange(newPerPage) {
  quotaStore.perPage = newPerPage;
  return aplicarFiltros();
}

function limpiarFiltros() {
  filters.sector_id = '';
  filters.tipo_comida = '';
  filters.sort = 'asc';
  return aplicarFiltros();
}

function cambiarPagina(page) {
  quotaStore.setPage(page);
  return cargarCupos();
}

function recargar() {
  return Promise.all([cargarSectores(), cargarCupos()]);
}

async function abrirConfirmacion(cupo) {
  if (!puedeEliminar.value || eliminando.value) return;

  const ok = await avisos.confirmar(
    `¿Querés eliminar el cupo de ${cupo?.tipoComida}? Esta acción no se puede deshacer.`,
    { titulo: 'Eliminar cupo', textoConfirmar: 'Eliminar', peligro: true }
  );
  if (!ok) return;
  cupoAEliminar.value = cupo;
  await eliminarCupo();
}

async function eliminarCupo() {
  if (
    !puedeEliminar.value ||
    !cupoAEliminar.value ||
    eliminando.value
  ) return;

  eliminando.value = true;

  try {
    await quotaService.deleteQuota(cupoAEliminar.value.id);
  } catch (error) {
    avisos.error(
      error.response?.data?.error ||
      'No pudimos eliminar el cupo. Intentá nuevamente.');
    return;
  } finally {
    eliminando.value = false;
  }

  cupoAEliminar.value = null;
  avisos.exito('Cupo eliminado correctamente.');
  await cargarCupos();
}

onMounted(() => {
  if (puedeListar.value) recargar();
});
</script>

<style scoped>
.btn-fx {
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s, background-color 0.2s, border-color 0.2s;
}
.btn-fx:hover:not(:disabled) { transform: translateY(-2px); }
.btn-fx:active:not(:disabled) { transform: translateY(0) scale(0.95); }
.btn-fx i { display: inline-block; transition: transform 0.3s ease; }
.btn-fx:hover:not(:disabled) i { transform: scale(1.12); }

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
  .btn-fx, .btn-fx i, .btn-shine::before {
    transition: none !important;
    transform: none !important;
  }
  .btn-shine::before { display: none; }
}
</style>
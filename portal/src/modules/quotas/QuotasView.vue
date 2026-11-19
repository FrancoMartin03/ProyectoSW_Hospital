<template>
  <div class="p-4 md:p-6 space-y-6 text-hospital-text">
    <!-- Usa los mismos colores, bordes y paneles que la vista de sectores. -->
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
          class="px-4 py-2 text-sm font-semibold rounded-xl bg-hospital-accent text-hospital-on-accent disabled:opacity-50">
          <i class="bi bi-plus-lg mr-1" aria-hidden="true"></i> Crear cupo
        </button>
        <button v-if="puedeListar" type="button" :disabled="quotaStore.loading || cargandoSectores"
          class="px-4 py-2 text-sm font-semibold border border-hospital-border rounded-xl text-hospital-accent hover:bg-hospital-soft disabled:opacity-50 disabled:cursor-not-allowed"
          @click="recargar">
          <i class="bi bi-arrow-clockwise mr-1" aria-hidden="true"></i> Actualizar
        </button>
      </div>
    </header>

    <p v-if="!puedeListar" role="alert" class="p-4 rounded-xl border border-hospital-border bg-hospital-secondary">
      No tenés permisos para consultar los cupos.
    </p>

    <template v-else>
      <!-- El componente muestra los controles y avisa las acciones a esta vista. -->
      <QuotaFilters :filters="filters" :sectors="sectores" :meals="comidas" :show-sector="puedeElegirSector"
        :loading="quotaStore.loading" :loading-sectors="cargandoSectores"
        @update:filters="actualizarFiltros" @filter="aplicarFiltros" @reset="limpiarFiltros" />

      <div v-if="errorSectores" role="status" class="p-4 rounded-xl bg-hospital-secondary border border-hospital-border text-sm flex flex-wrap items-center justify-between gap-2">
        <span>No pudimos cargar los nombres de los sectores.</span>
        <button type="button" class="text-hospital-accent underline" :disabled="cargandoSectores" @click="cargarSectores">
          Reintentar
        </button>
      </div>

      <section class="bg-hospital-secondary border border-hospital-border rounded-2xl shadow-xl overflow-hidden" :aria-busy="quotaStore.loading">
        <!-- Primero se muestran carga, error o vacío; la tabla usa la lista del store. -->
        <div v-if="quotaStore.loading" role="status" class="p-12 text-center text-hospital-subtle">
          <i class="bi bi-arrow-repeat mr-2" aria-hidden="true"></i> Cargando cupos…
        </div>
        <div v-else-if="quotaStore.error" role="alert" class="p-8 text-center space-y-3">
          <p class="text-hospital-strong">{{ quotaStore.error }}</p>
          <button type="button" class="text-hospital-accent underline" @click="cargarCupos">Reintentar</button>
        </div>
        <div v-else-if="quotaStore.quotaList.length === 0" class="p-12 text-center">
          <i class="bi bi-inbox text-3xl text-hospital-muted" aria-hidden="true"></i>
          <p class="font-semibold text-hospital-strong mt-3">No hay cupos para mostrar</p>
          <p class="text-hospital-subtle text-sm mt-1">Probá cambiando los filtros.</p>
        </div>
        <template v-else>
          <!-- Vista de tarjetas (móvil) -->
          <div class="block md:hidden p-4 space-y-3">
            <article
              v-for="cuota in quotaStore.quotaList"
              :key="cuota.id"
              class="bg-hospital-primary border border-hospital-border rounded-xl p-4 shadow-md space-y-3"
            >
              <div class="flex items-start justify-between gap-3 border-b border-hospital-border/60 pb-2.5">
                <div>
                  <span class="font-mono text-xs text-hospital-muted">#{{ cuota.id }}</span>
                  <h3 class="text-base font-bold text-hospital-strong m-0">{{ nombreSector(cuota.sector_id) }}</h3>
                </div>
                <span class="inline-block px-3 py-1 rounded-full bg-hospital-soft border border-hospital-border text-xs text-hospital-accent shrink-0">
                  {{ cuota.tipoComida }}
                </span>
              </div>

              <div class="flex items-center justify-between text-sm">
                <span class="text-hospital-subtle">Cantidad</span>
                <span class="font-semibold text-hospital-strong tabular-nums text-base">{{ cuota.cupo_maximo }}</span>
              </div>

              <div v-if="puedeEditar || puedeEliminar" class="flex flex-wrap justify-end gap-2 border-t border-hospital-border/60 pt-3">
                <button v-if="puedeEditar" type="button" :aria-label="`Editar cupo ${cuota.id}`" @click="abrirFormulario(cuota)"
                  :disabled="cargandoSectores || (puedeElegirSector && errorSectores)"
                  class="rounded-xl border border-hospital-border px-3 py-2 text-xs font-semibold text-hospital-accent disabled:opacity-50">Editar</button>
                <button v-if="puedeEliminar" type="button"
                  :disabled="eliminando"
                  class="rounded-xl border border-red-600 px-3 py-2 text-xs font-semibold text-red-500 disabled:opacity-50"
                  @click="abrirConfirmacion(cuota)">
                  Eliminar
                </button>
              </div>
            </article>
          </div>

          <!-- Vista de tabla (escritorio) -->
          <div class="hidden md:block overflow-x-auto">
            <table class="w-full text-left border-collapse">
              <caption class="sr-only">Cupos asignados por sector y comida</caption>
              <thead>
                <tr class="bg-hospital-primary text-xs uppercase tracking-wider text-hospital-accent border-b border-hospital-border">
                  <th scope="col" class="py-4 px-5 font-bold">ID</th>
                  <th scope="col" class="py-4 px-5 font-bold">Sector</th>
                  <th scope="col" class="py-4 px-5 font-bold">Comida</th>
                  <th scope="col" class="py-4 px-5 font-bold text-right">Cantidad</th>
                  <th v-if="puedeEditar || puedeEliminar" scope="col" class="py-4 px-5 font-bold text-right">Acciones</th>
                </tr>
              </thead>
              <tbody class="divide-y divide-hospital-border text-sm">
                <tr v-for="cuota in quotaStore.quotaList" :key="cuota.id" class="hover:bg-hospital-soft transition-colors">
                  <td class="py-4 px-5 font-mono text-hospital-muted">#{{ cuota.id }}</td>
                  <td class="py-4 px-5 font-semibold text-hospital-strong">{{ nombreSector(cuota.sector_id) }}</td>
                  <td class="py-4 px-5">
                    <span class="inline-block px-3 py-1 rounded-full bg-hospital-soft border border-hospital-border text-hospital-accent">
                      {{ cuota.tipoComida }}
                    </span>
                  </td>
                  <td class="py-4 px-5 text-right font-semibold text-hospital-strong tabular-nums">{{ cuota.cupo_maximo }}</td>
                  <td v-if="puedeEditar || puedeEliminar" class="py-4 px-5 text-right">
                    <button v-if="puedeEditar" type="button" :aria-label="`Editar cupo ${cuota.id}`" @click="abrirFormulario(cuota)"
                      :disabled="cargandoSectores || (puedeElegirSector && errorSectores)"
                      class="rounded-xl border border-hospital-border px-3 py-2 text-hospital-accent disabled:opacity-50">Editar</button>
                    <button v-if="puedeEliminar" type="button"
                      :disabled="eliminando" 
                      class="ml-2 rounded-xl border border-red-600 px-3 py-2 text-red-500 disabled:opacity-50"
                      @click="abrirConfirmacion(cuota)">
                      Eliminar
                    </button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </template>

        <!-- La API informa cantidad de páginas y el store conserva la página actual. -->
        <footer class="bg-hospital-primary px-5 py-4 border-t border-hospital-border flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div class="flex flex-wrap items-center gap-2 text-sm text-hospital-subtle">
            <label for="quota-per-page">Mostrar</label>
            <select id="quota-per-page" v-model.number="quotaStore.perPage" :disabled="quotaStore.loading"
              class="bg-hospital-secondary border border-hospital-border text-hospital-strong rounded-lg px-2 py-1"
              @change="aplicarFiltros">
              <option v-for="cantidad in [5, 10, 15, 20, 25]" :key="cantidad" :value="cantidad">{{ cantidad }}</option>
            </select>
            <span>por página · {{ total }} {{ total === 1 ? 'cupo' : 'cupos' }}</span>
          </div>
          <nav aria-label="Paginación de cupos" class="flex items-center gap-3 text-sm">
            <button type="button" :disabled="quotaStore.loading || quotaStore.currentPage <= 1"
              class="px-3 py-2 rounded-xl border border-hospital-border text-hospital-accent disabled:opacity-40 disabled:cursor-not-allowed"
              @click="cambiarPagina(quotaStore.currentPage - 1)">Anterior</button>
            <span class="text-hospital-subtle" aria-live="polite">Página {{ quotaStore.currentPage }} de {{ quotaStore.totalPages }}</span>
            <button type="button" :disabled="quotaStore.loading || quotaStore.currentPage >= quotaStore.totalPages"
              class="px-3 py-2 rounded-xl border border-hospital-border text-hospital-accent disabled:opacity-40 disabled:cursor-not-allowed"
              @click="cambiarPagina(quotaStore.currentPage + 1)">Siguiente</button>
          </nav>
        </footer>
      </section>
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
import { useAvisos } from '../../stores/avisosStore';

// Los stores conservan los cupos recibidos y los permisos del usuario.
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
  if (!guardando.value) formularioAbierto.value = false;
}

// Envía los nombres de entrada de la API, distintos de los campos de la tabla.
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
    avisos.error(error.response?.data?.error || 'No pudimos guardar el cupo. Intentá nuevamente.');
    erroresCampos.value = error.response?.data?.campos || {};
    return;
  } finally {
    guardando.value = false;
  }
  formularioAbierto.value = false;
  avisos.exito(editando ? 'Cupo actualizado correctamente.' : 'Cupo creado correctamente.');
  // Si falla esta consulta, el listado muestra su error sin invitar a repetir el guardado.
  await cargarCupos();
}

// Obtiene todas las páginas de sectores para mostrar sus nombres, si tiene permiso.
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

// El jefe conoce su sector por el perfil, sin pedir un listado que no tiene permitido.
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

// El servicio consulta la API y el store guarda la respuesta para la tabla.
async function cargarCupos() {
  try {
    let data = await quotaStore.fetchQuotas({ ...filters });
    // Si se eliminó la última página desde otra sesión, vuelve a una página válida.
    if (quotaStore.currentPage > quotaStore.totalPages) {
      quotaStore.setPage(quotaStore.totalPages);
      data = await quotaStore.fetchQuotas({ ...filters });
    }
    total.value = data.total;
  } catch {
    // El store ya guardó el mensaje que muestra el panel de error.
  }
}

// Recibe los cambios del componente y conserva el objeto reactivo de la vista.
function actualizarFiltros(nuevosFiltros) {
  Object.assign(filters, nuevosFiltros);
}

function aplicarFiltros() {
  quotaStore.currentPage = 1;
  return cargarCupos();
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

// Pide la confirmación común y, si se acepta, elimina el cupo.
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

// Elimina el cupo cuando el usuario confirma.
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

// Carga el listado al abrir la pantalla, como hace la vista de sectores.
onMounted(() => {
  if (puedeListar.value) recargar();
});

</script>
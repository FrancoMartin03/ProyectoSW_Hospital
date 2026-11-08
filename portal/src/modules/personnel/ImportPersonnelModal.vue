<!-- src/modules/personnel/ImportPersonnelModal.vue -->
<template>
  <Teleport to="body">
    <Transition name="modal-fade" :duration="{ enter: 500, leave: 250 }">
      <div v-if="isOpen" class="fixed inset-0 z-50 flex items-center justify-center p-4 modal-overlay backdrop-blur-md overflow-y-auto">
        <div class="modal-panel bg-hospital-secondary border border-hospital-border rounded-3xl shadow-2xl w-full max-w-4xl overflow-hidden text-hospital-text transform transition-all my-8">
          
          <!-- Encabezado -->
          <header class="py-5 px-8 bg-hospital-bar border-b border-hospital-border flex justify-between items-center">
            <div class="flex items-center gap-3">
              <div class="hdr-icon w-10 h-10 rounded-2xl bg-hospital-soft border border-hospital-border text-hospital-accent flex items-center justify-center shadow-inner">
                <i class="bi bi-file-earmark-arrow-up-fill text-lg"></i>
              </div>
              <div>
                <h3 class="text-hospital-strong font-bold text-lg tracking-tight m-0">Importación Masiva de Personal</h3>
                <Transition name="swap" mode="out-in">
                  <p :key="step" class="text-xs text-hospital-subtle m-0">{{ step === 1 ? 'Paso 1: Seleccionar archivo CSV' : 'Paso 2: Análisis y selección de registros' }}</p>
                </Transition>
              </div>
            </div>
            <button type="button" class="close-btn w-9 h-9 rounded-xl bg-hospital-primary border border-hospital-border text-hospital-muted hover:text-hospital-strong hover:border-hospital-accent transition-all flex items-center justify-center cursor-pointer" @click="close">
              <i class="bi bi-x-lg"></i>
            </button>
          </header>

          <!-- Contenido -->
          <div class="p-8 space-y-6 max-h-[70vh] overflow-y-auto custom-scrollbar">
            
            <Transition name="step" mode="out-in">

              <!-- INSTRUCCIONES Y CARGA DE ARCHIVO -->
              <div v-if="step === 1" key="step1" class="stagger-in space-y-5">
                <div class="bg-hospital-primary border border-hospital-border p-5 rounded-2xl space-y-3">
                  <p class="text-xs md:text-sm text-hospital-subtle m-0">
                    El archivo debe estar en formato <strong class="text-hospital-strong">CSV</strong> y contener los nombres en la primera línea:
                  </p>
                  <div class="bg-hospital-primary p-3 rounded-xl text-xs font-mono text-hospital-accent border border-hospital-border shadow-inner overflow-x-auto">
                    DNI, Nombre Completo, Tipo Personal, Tipo de Menu, Sector
                  </div>
                  <ul class="li-stagger text-xs text-hospital-subtle space-y-1.5 pl-4 list-disc">
                    <li><strong class="text-hospital-strong">DNI:</strong> 7 u 8 dígitos numéricos.</li>
                    <li><strong class="text-hospital-strong">Nombre Completo:</strong> Nombre y apellido.</li>
                    <li><strong class="text-hospital-strong">Tipo Personal:</strong> Nombre del tipo</li>
                    <li><strong class="text-hospital-strong">Tipo de Menu:</strong> Nombre del menú (ej: General, Vegano, Celíaco).</li>
                    <li><strong class="text-hospital-strong">Sector:</strong> Nombre del sector (opcional si es Residente).</li>
                  </ul>
                </div>

                <div class="space-y-2">
                  <label for="archivoCsvInput" class="block text-xs font-bold uppercase tracking-wider text-hospital-subtle">Seleccionar archivo CSV:</label>
                  <input 
                    type="file" 
                    id="archivoCsvInput" 
                    @change="file = $event.target.files[0]"
                    accept=".csv"
                    class="file-input w-full bg-hospital-primary border border-hospital-border text-hospital-strong text-xs rounded-xl px-4 py-3 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-xs file:font-semibold file:bg-hospital-soft file:text-hospital-accent hover:file:bg-hospital-border hover:border-hospital-accent/50 file:transition-all file:cursor-pointer cursor-pointer transition-all"
                    :class="file ? 'border-hospital-accent/60 ring-2 ring-hospital-accent/15' : ''"
                  >
                </div>

                <Transition name="fade-slide">
                  <div v-if="loading" class="flex items-center justify-center gap-3 py-4 text-hospital-accent">
                    <div class="w-5 h-5 border-2 border-hospital-accent border-t-transparent rounded-full animate-spin"></div>
                    <span class="text-xs font-medium animate-pulse">Analizando archivo y mapeando datos...</span>
                  </div>
                </Transition>
              </div>

              <!-- RESULTADOS Y PESTAÑAS DE CONFIRMACIÓN -->
              <div v-else key="step2" class="space-y-5">
                
                <!-- Pestañas (Tabs) estilo moderno -->
                <div class="tabs-bar flex flex-wrap justify-between items-center border-b border-hospital-border pb-3 gap-3">
                  <div class="flex flex-wrap gap-2">
                    <button 
                      type="button" 
                      class="tab-btn px-4 py-2 rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center gap-2"
                      :class="activeTab === 'nuevos' ? 'tab-on bg-hospital-accent text-hospital-on-accent shadow-md' : 'bg-hospital-primary text-hospital-subtle border border-hospital-border hover:bg-hospital-border/40'"
                      @click="activeTab = 'nuevos'"
                    >
                      Nuevos a Importar 
                      <span class="px-2 py-0.5 rounded-full text-[10px] transition-colors" :class="activeTab === 'nuevos' ? 'bg-hospital-primary text-hospital-accent' : 'bg-hospital-soft text-hospital-strong'">
                        {{ previewData.nuevos?.length || 0 }}
                      </span>
                    </button>

                    <button 
                      type="button" 
                      class="tab-btn px-4 py-2 rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center gap-2"
                      :class="activeTab === 'existentes' ? 'tab-on bg-hospital-accent text-hospital-on-accent shadow-md' : 'bg-hospital-primary text-hospital-subtle border border-hospital-border hover:bg-hospital-border/40'"
                      @click="activeTab = 'existentes'"
                    >
                      Ya Registrados 
                      <span class="px-2 py-0.5 rounded-full text-[10px] transition-colors" :class="activeTab === 'existentes' ? 'bg-hospital-primary text-hospital-accent' : 'bg-hospital-soft text-hospital-strong'">
                        {{ previewData.existentes?.length || 0 }}
                      </span>
                    </button>

                    <button 
                      type="button" 
                      class="tab-btn px-4 py-2 rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center gap-2"
                      :class="activeTab === 'errores' ? 'tab-on bg-red-600 text-white shadow-md' : 'bg-hospital-primary text-hospital-subtle border border-hospital-border hover:bg-hospital-border/40'"
                      @click="activeTab = 'errores'"
                    >
                      Con Errores 
                      <span class="px-2 py-0.5 rounded-full text-[10px] transition-colors" :class="activeTab === 'errores' ? 'bg-black light:bg-white text-red-400 light:text-red-600' : 'bg-red-950 light:bg-red-100 text-red-400 light:text-red-600'">
                        {{ previewData.errores?.length || 0 }}
                      </span>
                    </button>
                  </div>

                  <!-- Botones de selección rápida para la pestaña nuevos -->
                  <Transition name="fade-slide">
                    <div v-if="activeTab === 'nuevos'" class="flex items-center gap-2 text-xs">
                      <button type="button" class="quick-link text-hospital-accent hover:underline cursor-pointer" @click="selectAllItems(true)">Seleccionar todos</button>
                      <span class="text-hospital-muted/50">|</span>
                      <button type="button" class="quick-link text-hospital-muted hover:text-hospital-strong cursor-pointer" @click="selectAllItems(false)">Deseleccionar todos</button>
                    </div>
                  </Transition>
                </div>

                <!-- CONTENIDO DE PESTAÑAS -->
                <Transition name="tab" mode="out-in">

                  <!-- Tab 1: Nuevos  -->
                  <div v-if="activeTab === 'nuevos'" key="nuevos" class="space-y-3">
                    <div class="bg-hospital-primary/80 border border-hospital-accent/30 p-3 rounded-xl flex items-center justify-between text-xs text-hospital-accent">
                      <span><i class="bi bi-info-circle-fill me-1.5"></i> Haga clic en cualquier parte de la fila para seleccionar o deseleccionar el registro.</span>
                      <span class="font-bold">Seleccionados: <span :key="selectedItems.length" class="count-bump inline-block">{{ selectedItems.length }}</span> de {{ previewData.nuevos?.length || 0 }}</span>
                    </div>

                    <div class="bg-hospital-primary border border-hospital-border rounded-2xl overflow-hidden max-h-[280px] overflow-y-auto">
                      <table class="w-full text-left border-collapse text-xs">
                        <thead>
                          <tr class="bg-hospital-bar text-hospital-accent border-b border-hospital-border sticky top-0">
                            <th class="py-3 px-4 w-12 text-center">
                              <i class="bi bi-check-all text-sm"></i>
                            </th>
                            <th class="py-3 px-4 font-bold">DNI</th>
                            <th class="py-3 px-4 font-bold">Nombre Completo</th>
                            <th class="py-3 px-4 font-bold">Tipo</th>
                            <th class="py-3 px-4 font-bold">Menú</th>
                            <th class="py-3 px-4 font-bold">Sector</th>
                          </tr>
                        </thead>
                        <tbody class="divide-y divide-hospital-border/40">
                          <tr 
                            v-for="(item, index) in previewData.nuevos" 
                            :key="index" 
                            :style="{ '--i': index }"
                            class="tab-row transition-colors cursor-pointer group"
                            :class="isItemSelected(item) ? 'bg-hospital-accent/10 hover:bg-hospital-accent/15 border-l-4 border-l-hospital-accent' : 'hover:bg-hospital-border/30 opacity-70'"
                            @click="toggleSelectItem(item)"
                          >
                            <td class="py-3 px-4 text-center">
                              <input 
                                type="checkbox" 
                                :checked="isItemSelected(item)" 
                                @click.stop="toggleSelectItem(item)"
                                class="chk rounded bg-hospital-primary border-hospital-border text-hospital-accent focus:ring-0 cursor-pointer w-4 h-4"
                              >
                            </td>
                            <td class="py-3 px-4 font-mono font-bold text-hospital-strong group-hover:text-hospital-accent transition-colors">{{ item.dni }}</td>
                            <td class="py-3 px-4 text-hospital-text font-medium">{{ item.nombreCompleto || item.nombre_completo }}</td>
                            <td class="py-3 px-4 text-hospital-subtle">{{ item.nombre_tipo || item.tipoPersona || item.tipo_persona || '-' }}</td>
                            <td class="py-3 px-4 text-hospital-subtle">{{ item.nombre_menu || item.tipoMenu || item.tipo_menu || '-' }}</td>
                            <td class="py-3 px-4 text-hospital-subtle">{{ item.nombre_sector || item.sector || 'Sin sector fijo' }}</td>
                          </tr>
                          <tr v-if="!previewData.nuevos || previewData.nuevos.length === 0">
                            <td colspan="6" class="text-center py-6 text-hospital-muted italic">No hay registros nuevos para importar.</td>
                          </tr>
                        </tbody>
                      </table>
                    </div>
                  </div>

                  <!-- Tab 2: Existentes -->
                  <div v-else-if="activeTab === 'existentes'" key="existentes" class="space-y-3">
                    <p class="text-xs text-hospital-muted m-0">Las siguientes personas ya se encuentran registradas en el sistema y serán omitidas automáticamente:</p>
                    <div class="bg-hospital-primary border border-hospital-border rounded-2xl overflow-hidden max-h-[300px] overflow-y-auto">
                      <table class="w-full text-left border-collapse text-xs">
                        <thead>
                          <tr class="bg-hospital-bar text-hospital-accent border-b border-hospital-border sticky top-0">
                            <th class="py-3 px-4 font-bold">DNI</th>
                            <th class="py-3 px-4 font-bold">Nombre Completo</th>
                            <th class="py-3 px-4 font-bold">Tipo</th>
                            <th class="py-3 px-4 font-bold">Menú</th>
                          </tr>
                        </thead>
                        <tbody class="divide-y divide-hospital-border/40">
                          <tr v-for="(item, index) in previewData.existentes" :key="index" :style="{ '--i': index }" class="tab-row hover:bg-red-950/10 light:hover:bg-red-50 transition-colors">
                            <td class="py-2.5 px-4 font-mono font-bold text-hospital-strong">{{ item.dni }}</td>
                            <td class="py-2.5 px-4 text-hospital-text">{{ item.nombreCompleto || item.nombre_completo }}</td>
                            <td class="py-2.5 px-4 text-hospital-subtle">{{ item.nombre_tipo || item.tipoPersona || item.tipo_persona || '-' }}</td>
                            <td class="py-2.5 px-4 text-hospital-subtle">{{ item.nombre_menu || item.tipoMenu || item.tipo_menu || '-' }}</td>
                          </tr>
                          <tr v-if="!previewData.existentes || previewData.existentes.length === 0">
                            <td colspan="4" class="text-center py-6 text-hospital-muted italic">No hay registros existentes repetidos.</td>
                          </tr>
                        </tbody>
                      </table>
                    </div>
                  </div>

                  <!-- Tab 3: Errores -->
                  <div v-else key="errores" class="space-y-3">
                    <p class="text-xs text-red-400 light:text-red-600 m-0">Los siguientes registros presentaron fallos o campos vacíos y no podrán importarse:</p>
                    <div class="bg-hospital-primary border border-red-950 light:border-red-200 rounded-2xl overflow-hidden max-h-[300px] overflow-y-auto">
                      <table class="w-full text-left border-collapse text-xs">
                        <thead>
                          <tr class="bg-red-950/40 light:bg-red-100 text-red-300 light:text-red-700 border-b border-red-900/50 light:border-red-300 sticky top-0">
                            <th class="py-3 px-4 font-bold">Fila CSV</th>
                            <th class="py-3 px-4 font-bold">DNI Ingresado</th>
                            <th class="py-3 px-4 font-bold">Nombre Ingresado</th>
                            <th class="py-3 px-4 font-bold">Motivo del Error</th>
                          </tr>
                        </thead>
                        <tbody class="divide-y divide-hospital-border/40">
                          <tr v-for="(err, index) in previewData.errores" :key="index" :style="{ '--i': index }" class="tab-row hover:bg-red-950/20 light:hover:bg-red-50 transition-colors">
                            <td class="py-2.5 px-4 font-mono text-hospital-muted">#{{ err.fila || err.row }}</td>
                            <td class="py-2.5 px-4 font-mono font-bold text-hospital-strong">{{ err.dni || '-' }}</td>
                            <td class="py-2.5 px-4 text-hospital-text">{{ err.nombreCompleto || err.nombre || '-' }}</td>
                            <td class="py-2.5 px-4 text-red-400 light:text-red-600 font-medium">{{ err.error || err.motivo }}</td>
                          </tr>
                          <tr v-if="!previewData.errores || previewData.errores.length === 0">
                            <td colspan="4" class="text-center py-6 text-hospital-muted italic">¡Excelente! No se detectaron errores en el archivo.</td>
                          </tr>
                        </tbody>
                      </table>
                    </div>
                  </div>

                </Transition>

              </div>

            </Transition>

          </div>

          <!-- Pie del Modal -->
          <footer class="py-4 px-8 bg-hospital-bar border-t border-hospital-border flex justify-between items-center">
            <button type="button" class="btn-fx px-5 py-2.5 text-xs font-medium text-hospital-subtle bg-transparent border border-hospital-border rounded-xl hover:bg-hospital-border/40 transition-all cursor-pointer active:scale-95" @click="close">
              Cancelar
            </button>
            
            <div>
              <button 
                v-if="step === 1" 

                type="button" 
                class="btn-fx btn-shine btn-main relative overflow-hidden px-6 py-2.5 text-xs font-bold text-hospital-on-accent bg-hospital-accent rounded-xl hover:bg-hospital-accent-hover transition-all cursor-pointer shadow-lg shadow-hospital-accent/20 active:scale-95 flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
                :disabled="!file || loading"
                @click="handleAnalyze"
              >
                <i class="bi bi-search"></i> Analizar Archivo
              </button>

              <button 
                v-if="step === 2" 

                type="button" 
                class="btn-fx btn-main px-6 py-2.5 text-xs font-bold text-white bg-emerald-600 rounded-xl hover:bg-emerald-700 transition-all cursor-pointer shadow-lg shadow-emerald-900/30 active:scale-95 flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
                :disabled="selectedItems.length === 0"
                @click="handleConfirm"
              >
                <i class="bi bi-check2-square"></i> Importar Seleccionados (<span :key="selectedItems.length" class="count-bump inline-block">{{ selectedItems.length }}</span>)
              </button>
            </div>
          </footer>

        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { ref, watch, onMounted, onBeforeUnmount } from 'vue';
import { personnelService } from '../../services/personnelService';

const props = defineProps({
  isOpen: Boolean
});

const emit = defineEmits(['close', 'success']);

const step = ref(1); 
const file = ref(null);
const loading = ref(false);
const activeTab = ref('nuevos');

const previewData = ref({
  nuevos: [],
  existentes: [],
  errores: []
});

const selectedItems = ref([]);

watch(() => props.isOpen, (val) => {
  if (val) {
    step.value = 1;
    file.value = null;
    loading.value = false;
    activeTab.value = 'nuevos';
    previewData.value = { nuevos: [], existentes: [], errores: [] };
    selectedItems.value = [];
  }
});

const handleAnalyze = async () => {
  if (!file.value) return;
  loading.value = true;
  try {
    const data = await personnelService.previewCsv(file.value);
    previewData.value = data;
    // Seleccionamos todos por defecto al cargar
    selectedItems.value = [...(data.nuevos || [])];
    step.value = 2;
  } catch (error) {
    alert(error.response?.data?.error || 'Error al analizar el archivo CSV.');
  } finally {
    loading.value = false;
  }
};

const isItemSelected = (item) => {
  return selectedItems.value.some(i => i.dni === item.dni);
};

const toggleSelectItem = (item) => {
  const index = selectedItems.value.findIndex(i => i.dni === item.dni);
  if (index > -1) {
    selectedItems.value.splice(index, 1);
  } else {
    selectedItems.value.push(item);
  }
};

const selectAllItems = (select) => {
  if (select) {
    selectedItems.value = [...previewData.value.nuevos];
  } else {
    selectedItems.value = [];
  }
};

const handleConfirm = async () => {
  try {
    await personnelService.confirmImport(selectedItems.value);
    emit('success');
    close();
  } catch (error) {
    alert(error.response?.data?.error || 'Error al confirmar la importación.');
  }
};

const close = () => {
  emit('close');
};

// Cerrar con la tecla Escape
const onKeydown = (e) => {
  if (e.key === 'Escape' && props.isOpen) close();
};
onMounted(() => window.addEventListener('keydown', onKeydown));
onBeforeUnmount(() => window.removeEventListener('keydown', onKeydown));
</script>

<style scoped>
/* Colores que dependen del tema */
.modal-overlay { background: var(--overlay); }

/* ---------- Apertura / cierre ---------- */
.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.25s ease;
}
.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}
.modal-fade-enter-active .modal-panel {
  transition: transform 0.5s cubic-bezier(0.34, 1.56, 0.64, 1), opacity 0.3s ease;
}
.modal-fade-leave-active .modal-panel {
  transition: transform 0.22s ease-in, opacity 0.2s ease;
}
.modal-fade-enter-from .modal-panel {
  transform: translateY(32px) scale(0.94);
  opacity: 0;
}
.modal-fade-leave-to .modal-panel {
  transform: translateY(16px) scale(0.97);
  opacity: 0;
}

/* ---------- Encabezado ---------- */
.hdr-icon { animation: iconSpring 0.7s 0.15s cubic-bezier(0.34, 1.56, 0.64, 1) backwards; }
@keyframes iconSpring {
  0%   { transform: scale(0) rotate(-90deg); }
  100% { transform: scale(1) rotate(0); }
}
.close-btn i { display: inline-block; transition: transform 0.35s cubic-bezier(0.34, 1.56, 0.64, 1); }
.close-btn:hover i { transform: rotate(90deg) scale(1.1); }
.close-btn:active { transform: scale(0.9); }

.swap-enter-active, .swap-leave-active { transition: opacity 0.2s ease, transform 0.2s ease; }
.swap-enter-from { opacity: 0; transform: translateY(6px); }
.swap-leave-to   { opacity: 0; transform: translateY(-6px); }

/* ---------- Cambio de paso ---------- */
.step-enter-active { transition: opacity 0.35s ease, transform 0.4s cubic-bezier(0.22, 1, 0.36, 1); }
.step-leave-active { transition: opacity 0.2s ease, transform 0.2s ease; }
.step-enter-from { opacity: 0; transform: translateX(30px); }
.step-leave-to   { opacity: 0; transform: translateX(-30px); }

/* ---------- Cambio de pestaña ---------- */
.tab-enter-active { transition: opacity 0.3s ease, transform 0.35s cubic-bezier(0.22, 1, 0.36, 1); }
.tab-leave-active { transition: opacity 0.15s ease, transform 0.15s ease; }
.tab-enter-from { opacity: 0; transform: translateY(12px); }
.tab-leave-to   { opacity: 0; transform: translateY(-6px); }

/* ---------- Mensajes que aparecen / desaparecen ---------- */
.fade-slide-enter-active, .fade-slide-leave-active { transition: opacity 0.3s ease, transform 0.3s ease; }
.fade-slide-enter-from, .fade-slide-leave-to { opacity: 0; transform: translateY(8px); }

/* ---------- Entrada escalonada (paso 1) ---------- */
.stagger-in > * { animation: fieldIn 0.5s cubic-bezier(0.22, 1, 0.36, 1) backwards; }
.stagger-in > *:nth-child(1) { animation-delay: 0.05s; }
.stagger-in > *:nth-child(2) { animation-delay: 0.15s; }
.stagger-in > *:nth-child(3) { animation-delay: 0.25s; }
.li-stagger li { animation: slideIn 0.45s cubic-bezier(0.22, 1, 0.36, 1) backwards; }
.li-stagger li:nth-child(1) { animation-delay: 0.2s; }
.li-stagger li:nth-child(2) { animation-delay: 0.28s; }
.li-stagger li:nth-child(3) { animation-delay: 0.36s; }
.li-stagger li:nth-child(4) { animation-delay: 0.44s; }
.li-stagger li:nth-child(5) { animation-delay: 0.52s; }

@keyframes fieldIn {
  from { opacity: 0; transform: translateY(16px); }
  to   { opacity: 1; transform: translateY(0); }
}
@keyframes slideIn {
  from { opacity: 0; transform: translateX(-14px); }
  to   { opacity: 1; transform: translateX(0); }
}

/* ---------- Pestañas ---------- */
.tab-btn { transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), background-color 0.2s, box-shadow 0.2s; }
.tab-btn:hover { transform: translateY(-2px); }
.tab-btn:active { transform: scale(0.95); }
.tab-on { animation: tabPop 0.4s cubic-bezier(0.34, 1.56, 0.64, 1); }
@keyframes tabPop {
  0%   { transform: scale(0.88); }
  100% { transform: scale(1); }
}
.quick-link { transition: transform 0.2s ease, color 0.2s ease; }
.quick-link:hover { transform: translateY(-1px); }

/* ---------- Filas y selección ---------- */
.tab-row {
  animation: rowIn 0.4s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  animation-delay: calc(min(var(--i, 0), 14) * 35ms);
}
@keyframes rowIn {
  from { opacity: 0; transform: translateX(-12px); }
  to   { opacity: 1; transform: translateX(0); }
}

.chk { transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1); }
.chk:hover { transform: scale(1.2); }
.chk:checked { animation: chkPop 0.35s cubic-bezier(0.34, 1.56, 0.64, 1); }
@keyframes chkPop {
  0%   { transform: scale(0.6); }
  60%  { transform: scale(1.35); }
  100% { transform: scale(1); }
}

/* Contador que "salta" cuando cambia */
.count-bump { animation: countBump 0.35s cubic-bezier(0.34, 1.56, 0.64, 1); }
@keyframes countBump {
  0%   { transform: translateY(-6px) scale(1.5); opacity: 0.4; }
  100% { transform: translateY(0) scale(1); opacity: 1; }
}

/* ---------- Botones ---------- */
.btn-fx {
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s, background-color 0.2s, border-color 0.2s;
}
.btn-fx:hover:not(:disabled) { transform: translateY(-2px); }
.btn-fx:active:not(:disabled) { transform: translateY(0) scale(0.95); }
.btn-main i { display: inline-block; }
.btn-main:hover:not(:disabled) i { animation: iconWiggle 0.6s ease; }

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

@keyframes iconWiggle {
  0%, 100% { transform: rotate(0) scale(1); }
  25% { transform: rotate(-14deg) scale(1.2); }
  50% { transform: rotate(10deg) scale(1.2); }
  75% { transform: rotate(-6deg) scale(1.05); }
}

/* ---------- Accesibilidad ---------- */
@media (prefers-reduced-motion: reduce) {
  .hdr-icon, .stagger-in > *, .li-stagger li, .tab-row, .tab-on, .chk:checked,
  .count-bump, .btn-main:hover:not(:disabled) i { animation: none !important; }
  .modal-fade-enter-active .modal-panel, .modal-fade-leave-active .modal-panel,
  .step-enter-active, .step-leave-active, .tab-enter-active, .tab-leave-active,
  .swap-enter-active, .swap-leave-active, .fade-slide-enter-active, .fade-slide-leave-active,
  .btn-fx, .tab-btn, .close-btn i { transition: none; }
  .btn-fx:hover:not(:disabled), .tab-btn:hover { transform: none; }
  .btn-shine::before { display: none; }
}
</style>
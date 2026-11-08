<!-- src/modules/personnel/ImportPersonnelModal.vue -->
<template>
  <Teleport to="body">
    <Transition name="modal-fade">
      <div v-if="isOpen" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md overflow-y-auto">
        <div class="bg-[#0d3330] border border-[#164e4b] rounded-3xl shadow-2xl w-full max-w-4xl overflow-hidden text-[#e2e8f0] transform transition-all my-8">
          
          <!-- Encabezado -->
          <header class="py-5 px-8 bg-[#071f1d] border-b border-[#164e4b] flex justify-between items-center">
            <div class="flex items-center gap-3">
              <div class="w-10 h-10 rounded-2xl bg-[#134642] border border-[#164e4b] text-[#3bf4c7] flex items-center justify-center shadow-inner">
                <i class="bi bi-file-earmark-arrow-up-fill text-lg"></i>
              </div>
              <div>
                <h3 class="text-white font-bold text-lg tracking-tight m-0">Importación Masiva de Personal</h3>
                <p class="text-xs text-gray-300 m-0">{{ step === 1 ? 'Paso 1: Seleccionar archivo CSV' : 'Paso 2: Análisis y selección de registros' }}</p>
              </div>
            </div>
            <button type="button" class="w-9 h-9 rounded-xl bg-[#051614] border border-[#164e4b] text-gray-400 hover:text-white hover:border-[#3bf4c7] transition-all flex items-center justify-center cursor-pointer" @click="close">
              <i class="bi bi-x-lg"></i>
            </button>
          </header>

          <!-- Contenido -->
          <div class="p-8 space-y-6 max-h-[70vh] overflow-y-auto custom-scrollbar">
            
            <!-- INSTRUCCIONES Y CARGA DE ARCHIVO -->
            <div v-if="step === 1" class="space-y-5">
              <div class="bg-[#051614] border border-[#164e4b] p-5 rounded-2xl space-y-3">
                <p class="text-xs md:text-sm text-gray-300 m-0">
                  El archivo debe estar en formato <strong class="text-white">CSV</strong> y contener los nombres en la primera línea:
                </p>
                <div class="bg-black/80 p-3 rounded-xl text-xs font-mono text-[#3bf4c7] border border-[#164e4b] shadow-inner overflow-x-auto">
                  DNI, Nombre Completo, Tipo Personal, Tipo de Menu, Sector
                </div>
                <ul class="text-xs text-gray-300 space-y-1.5 pl-4 list-disc">
                  <li><strong class="text-white">DNI:</strong> 7 u 8 dígitos numéricos.</li>
                  <li><strong class="text-white">Nombre Completo:</strong> Nombre y apellido.</li>
                  <li><strong class="text-white">Tipo Personal:</strong> Nombre del tipo</li>
                  <li><strong class="text-white">Tipo de Menu:</strong> Nombre del menú (ej: General, Vegano, Celíaco).</li>
                  <li><strong class="text-white">Sector:</strong> Nombre del sector (opcional si es Residente).</li>
                </ul>
              </div>

              <div class="space-y-2">
                <label for="archivoCsvInput" class="block text-xs font-bold uppercase tracking-wider text-gray-300">Seleccionar archivo CSV:</label>
                <input 
                  type="file" 
                  id="archivoCsvInput" 
                  @change="file = $event.target.files[0]"
                  accept=".csv"
                  class="w-full bg-[#051614] border border-[#164e4b] text-white text-xs rounded-xl px-4 py-3 file:mr-4 file:py-2 file:px-4 file:rounded-lg file:border-0 file:text-xs file:font-semibold file:bg-[#134642] file:text-[#3bf4c7] hover:file:bg-[#164e4b] cursor-pointer"
                >
              </div>

              <div v-if="loading" class="flex items-center justify-center gap-3 py-4 text-[#3bf4c7]">
                <div class="w-5 h-5 border-2 border-[#3bf4c7] border-t-transparent rounded-full animate-spin"></div>
                <span class="text-xs font-medium">Analizando archivo y mapeando datos...</span>
              </div>
            </div>

            <!-- RESULTADOS Y PESTAÑAS DE CONFIRMACIÓN -->
            <div v-if="step === 2" class="space-y-5">
              
              <!-- Pestañas (Tabs) estilo moderno -->
              <div class="flex flex-wrap justify-between items-center border-b border-[#164e4b] pb-3 gap-3">
                <div class="flex flex-wrap gap-2">
                  <button 
                    type="button" 
                    class="px-4 py-2 rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center gap-2"
                    :class="activeTab === 'nuevos' ? 'bg-[#3bf4c7] text-[#051614] shadow-md' : 'bg-[#051614] text-gray-300 border border-[#164e4b] hover:bg-[#164e4b]/40'"
                    @click="activeTab = 'nuevos'"
                  >
                    Nuevos a Importar 
                    <span class="px-2 py-0.5 rounded-full text-[10px]" :class="activeTab === 'nuevos' ? 'bg-[#051614] text-[#3bf4c7]' : 'bg-[#134642] text-white'">
                      {{ previewData.nuevos?.length || 0 }}
                    </span>
                  </button>

                  <button 
                    type="button" 
                    class="px-4 py-2 rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center gap-2"
                    :class="activeTab === 'existentes' ? 'bg-[#3bf4c7] text-[#051614] shadow-md' : 'bg-[#051614] text-gray-300 border border-[#164e4b] hover:bg-[#164e4b]/40'"
                    @click="activeTab = 'existentes'"
                  >
                    Ya Registrados 
                    <span class="px-2 py-0.5 rounded-full text-[10px]" :class="activeTab === 'existentes' ? 'bg-[#051614] text-[#3bf4c7]' : 'bg-[#134642] text-white'">
                      {{ previewData.existentes?.length || 0 }}
                    </span>
                  </button>

                  <button 
                    type="button" 
                    class="px-4 py-2 rounded-xl text-xs font-bold transition-all cursor-pointer flex items-center gap-2"
                    :class="activeTab === 'errores' ? 'bg-red-600 text-white shadow-md' : 'bg-[#051614] text-gray-300 border border-[#164e4b] hover:bg-[#164e4b]/40'"
                    @click="activeTab = 'errores'"
                  >
                    Con Errores 
                    <span class="px-2 py-0.5 rounded-full text-[10px]" :class="activeTab === 'errores' ? 'bg-black text-red-400' : 'bg-red-950 text-red-400'">
                      {{ previewData.errores?.length || 0 }}
                    </span>
                  </button>
                </div>

                <!-- Botones de selección rápida para la pestaña nuevos -->
                <div v-if="activeTab === 'nuevos'" class="flex items-center gap-2 text-xs">
                  <button type="button" class="text-[#3bf4c7] hover:underline cursor-pointer" @click="selectAllItems(true)">Seleccionar todos</button>
                  <span class="text-gray-600">|</span>
                  <button type="button" class="text-gray-400 hover:text-white cursor-pointer" @click="selectAllItems(false)">Deseleccionar todos</button>
                </div>
              </div>

              <!-- CONTENIDO DE PESTAÑAS -->
              <!-- Tab 1: Nuevos  -->
              <div v-show="activeTab === 'nuevos'" class="space-y-3">
                <div class="bg-[#051614]/80 border border-[#3bf4c7]/30 p-3 rounded-xl flex items-center justify-between text-xs text-[#3bf4c7]">
                  <span><i class="bi bi-info-circle-fill me-1.5"></i> Haga clic en cualquier parte de la fila para seleccionar o deseleccionar el registro.</span>
                  <span class="font-bold">Seleccionados: {{ selectedItems.length }} de {{ previewData.nuevos?.length || 0 }}</span>
                </div>

                <div class="bg-[#051614] border border-[#164e4b] rounded-2xl overflow-hidden max-h-[280px] overflow-y-auto">
                  <table class="w-full text-left border-collapse text-xs">
                    <thead>
                      <tr class="bg-[#071f1d] text-[#3bf4c7] border-b border-[#164e4b] sticky top-0">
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
                    <tbody class="divide-y divide-[#164e4b]/40">
                      <tr 
                        v-for="(item, index) in previewData.nuevos" 
                        :key="index" 
                        class="transition-colors cursor-pointer group"
                        :class="isItemSelected(item) ? 'bg-[#3bf4c7]/10 hover:bg-[#3bf4c7]/15 border-l-4 border-l-[#3bf4c7]' : 'hover:bg-[#164e4b]/30 opacity-70'"
                        @click="toggleSelectItem(item)"
                      >
                        <td class="py-3 px-4 text-center">
                          <input 
                            type="checkbox" 
                            :checked="isItemSelected(item)" 
                            @click.stop="toggleSelectItem(item)"
                            class="rounded bg-[#051614] border-[#164e4b] text-[#3bf4c7] focus:ring-0 cursor-pointer w-4 h-4"
                          >
                        </td>
                        <td class="py-3 px-4 font-mono font-bold text-white group-hover:text-[#3bf4c7] transition-colors">{{ item.dni }}</td>
                        <td class="py-3 px-4 text-gray-200 font-medium">{{ item.nombreCompleto || item.nombre_completo }}</td>
                        <td class="py-3 px-4 text-gray-300">{{ item.nombre_tipo || item.tipoPersona || item.tipo_persona || '-' }}</td>
                        <td class="py-3 px-4 text-gray-300">{{ item.nombre_menu || item.tipoMenu || item.tipo_menu || '-' }}</td>
                        <td class="py-3 px-4 text-gray-300">{{ item.nombre_sector || item.sector || 'Sin sector fijo' }}</td>
                      </tr>
                      <tr v-if="!previewData.nuevos || previewData.nuevos.length === 0">
                        <td colspan="6" class="text-center py-6 text-gray-500 italic">No hay registros nuevos para importar.</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>

              <!-- Tab 2: Existentes -->
              <div v-show="activeTab === 'existentes'" class="space-y-3">
                <p class="text-xs text-gray-400 m-0">Las siguientes personas ya se encuentran registradas en el sistema y serán omitidas automáticamente:</p>
                <div class="bg-[#051614] border border-[#164e4b] rounded-2xl overflow-hidden max-h-[300px] overflow-y-auto">
                  <table class="w-full text-left border-collapse text-xs">
                    <thead>
                      <tr class="bg-[#071f1d] text-[#3bf4c7] border-b border-[#164e4b] sticky top-0">
                        <th class="py-3 px-4 font-bold">DNI</th>
                        <th class="py-3 px-4 font-bold">Nombre Completo</th>
                        <th class="py-3 px-4 font-bold">Tipo</th>
                        <th class="py-3 px-4 font-bold">Menú</th>
                      </tr>
                    </thead>
                    <tbody class="divide-y divide-[#164e4b]/40">
                      <tr v-for="(item, index) in previewData.existentes" :key="index" class="hover:bg-red-950/10">
                        <td class="py-2.5 px-4 font-mono font-bold text-white">{{ item.dni }}</td>
                        <td class="py-2.5 px-4 text-gray-200">{{ item.nombreCompleto || item.nombre_completo }}</td>
                        <td class="py-2.5 px-4 text-gray-300">{{ item.nombre_tipo || item.tipoPersona || item.tipo_persona || '-' }}</td>
                        <td class="py-2.5 px-4 text-gray-300">{{ item.nombre_menu || item.tipoMenu || item.tipo_menu || '-' }}</td>
                      </tr>
                      <tr v-if="!previewData.existentes || previewData.existentes.length === 0">
                        <td colspan="4" class="text-center py-6 text-gray-500 italic">No hay registros existentes repetidos.</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>

              <!-- Tab 3: Errores -->
              <div v-show="activeTab === 'errores'" class="space-y-3">
                <p class="text-xs text-red-400 m-0">Los siguientes registros presentaron fallos o campos vacíos y no podrán importarse:</p>
                <div class="bg-[#051614] border border-red-950 rounded-2xl overflow-hidden max-h-[300px] overflow-y-auto">
                  <table class="w-full text-left border-collapse text-xs">
                    <thead>
                      <tr class="bg-red-950/40 text-red-300 border-b border-red-900/50 sticky top-0">
                        <th class="py-3 px-4 font-bold">Fila CSV</th>
                        <th class="py-3 px-4 font-bold">DNI Ingresado</th>
                        <th class="py-3 px-4 font-bold">Nombre Ingresado</th>
                        <th class="py-3 px-4 font-bold">Motivo del Error</th>
                      </tr>
                    </thead>
                    <tbody class="divide-y divide-[#164e4b]/40">
                      <tr v-for="(err, index) in previewData.errores" :key="index" class="hover:bg-red-950/20">
                        <td class="py-2.5 px-4 font-mono text-gray-400">#{{ err.fila || err.row }}</td>
                        <td class="py-2.5 px-4 font-mono font-bold text-white">{{ err.dni || '-' }}</td>
                        <td class="py-2.5 px-4 text-gray-200">{{ err.nombreCompleto || err.nombre || '-' }}</td>
                        <td class="py-2.5 px-4 text-red-400 font-medium">{{ err.error || err.motivo }}</td>
                      </tr>
                      <tr v-if="!previewData.errores || previewData.errores.length === 0">
                        <td colspan="4" class="text-center py-6 text-gray-500 italic">¡Excelente! No se detectaron errores en el archivo.</td>
                      </tr>
                    </tbody>
                  </table>
                </div>
              </div>

            </div>

          </div>

          <!-- Pie del Modal -->
          <footer class="py-4 px-8 bg-[#071f1d] border-t border-[#164e4b] flex justify-between items-center">
            <button type="button" class="px-5 py-2.5 text-xs font-medium text-gray-300 bg-transparent border border-[#164e4b] rounded-xl hover:bg-[#164e4b]/40 transition-all cursor-pointer" @click="close">
              Cancelar
            </button>
            
            <div>
              <button 
                v-if="step === 1" 
                type="button" 
                class="px-6 py-2.5 text-xs font-bold text-[#051614] bg-[#3bf4c7] rounded-xl hover:bg-[#22d3a7] transition-all cursor-pointer shadow-lg shadow-[#3bf4c7]/20 active:scale-95 flex items-center gap-2"
                :disabled="!file || loading"
                @click="handleAnalyze"
              >
                <i class="bi bi-search"></i> Analizar Archivo
              </button>

              <button 
                v-if="step === 2" 
                type="button" 
                class="px-6 py-2.5 text-xs font-bold text-white bg-emerald-600 rounded-xl hover:bg-emerald-700 transition-all cursor-pointer shadow-lg shadow-emerald-900/30 active:scale-95 flex items-center gap-2"
                :disabled="selectedItems.length === 0"
                @click="handleConfirm"
              >
                <i class="bi bi-check2-square"></i> Importar Seleccionados ({{ selectedItems.length }})
              </button>
            </div>
          </footer>

        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { ref, watch } from 'vue';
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
</script>

<style scoped>
.modal-fade-enter-active,
.modal-fade-leave-active {
  transition: opacity 0.25s ease;
}
.modal-fade-enter-from,
.modal-fade-leave-to {
  opacity: 0;
}
</style>
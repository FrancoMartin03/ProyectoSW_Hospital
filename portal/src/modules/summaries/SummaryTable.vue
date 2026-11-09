<!-- src/modules/summaries/SummaryTable.vue -->
<template>
  <div>
    <!-- VISTA DE TABLA (para versión de escritorio) -->
    <div class="hidden md:block overflow-x-auto">
      <table class="w-full text-left border-collapse">
        <thead>
          <tr class="bg-[#051614]/80 text-xs uppercase tracking-wider text-[#3bf4c7] border-b border-[#164e4b]">
            <th class="py-3.5 px-4 pl-6 font-bold">Criterio / Grupo</th>
            
            <!-- Columnas específicas según la pestaña activa -->
            <template v-if="activeTab === 'requests'">
              <th class="py-3.5 px-4 font-bold text-center">Regulares</th>
              <th class="py-3.5 px-4 font-bold text-center">Excepciones</th>
              <th class="py-3.5 px-4 font-bold text-center">Residentes</th>
              <th class="py-3.5 px-4 pr-6 font-bold text-right">Total Solicitudes</th>
            </template>

            <template v-else-if="activeTab === 'authorizations'">
              <th class="py-3.5 px-4 font-bold text-center">Total Pedidos</th>
              <th class="py-3.5 px-4 font-bold text-center">Total Autorizados</th>
              <th class="py-3.5 px-4 font-bold text-center">Diferencia</th>
              <th class="py-3.5 px-4 font-bold text-center">Regulares</th>
              <th class="py-3.5 px-4 font-bold text-center">Excepciones</th>
              <th class="py-3.5 px-4 pr-6 font-bold text-center">Residentes</th>
            </template>

            <template v-else-if="activeTab === 'deliveries'">
              <th class="py-3.5 px-4 font-bold text-center">Total Autorizados</th>
              <th class="py-3.5 px-4 font-bold text-center">Total Entregas</th>
              <th class="py-3.5 px-4 font-bold text-center">Diferencia</th>
              <th class="py-3.5 px-4 font-bold text-center">Regulares</th>
              <th class="py-3.5 px-4 font-bold text-center">Excepciones</th>
              <th class="py-3.5 px-4 pr-6 font-bold text-center">Residentes</th>
            </template>
          </tr>
        </thead>
        <tbody class="divide-y divide-[#164e4b]/40 text-sm">
          <template v-if="resumenData && resumenData.length > 0">
            <tr 
              v-for="(item, index) in resumenData" 
              :key="index" 
              class="hover:bg-[#3bf4c7]/5 transition-all duration-150 group"
            >
              <!-- Grupo / Criterio -->
              <td class="py-3.5 px-4 pl-6 font-semibold text-white group-hover:text-[#3bf4c7] transition-colors">
                {{ getGrupoText(item) }}
              </td>

              <!-- RENDER SOLICITUDES -->
              <template v-if="activeTab === 'requests'">
                <td class="py-3.5 px-4 text-center font-mono text-[#cbd5e1]">
                  {{ item['Totales Regulares'] ?? item.total_regulares ?? item.totales_regulares ?? item.regulares ?? 0 }}
                </td>
                <td class="py-3.5 px-4 text-center font-mono text-[#cbd5e1]">
                  {{ item['Totales Excepciones'] ?? item.total_excepciones ?? item.totales_excepciones ?? item.excepciones ?? 0 }}
                </td>
                <td class="py-3.5 px-4 text-center font-mono text-[#cbd5e1]">
                  {{ item['Totales Residentes'] ?? item.total_residentes ?? item.totales_residentes ?? item.residentes ?? 0 }}
                </td>
                <td class="py-3.5 px-4 pr-6 text-right font-mono font-bold text-[#3bf4c7] text-base">
                  {{ item['Total Solicitudes'] ?? item.total_solicitudes ?? item.total ?? 0 }}
                </td>
              </template>

              <!-- RENDER AUTORIZACIONES -->
              <template v-else-if="activeTab === 'authorizations'">
                <td class="py-3.5 px-4 text-center font-mono text-[#cbd5e1]">
                  {{ item['Total Pedidos'] ?? item.total_pedidos ?? 0 }}
                </td>
                <td class="py-3.5 px-4 text-center font-mono font-bold text-[#3bf4c7]">
                  {{ item['Total Autorizados'] ?? item.total_autorizados ?? 0 }}
                </td>
                <td class="py-3.5 px-4 text-center font-mono">
                  <span :class="getDiferenciaColor(item['Diferencia'] ?? item.diferencia)">
                    {{ item['Diferencia'] ?? item.diferencia ?? 0 }}
                  </span>
                </td>
                <td class="py-3.5 px-4 text-center font-mono text-[#cbd5e1]">
                  {{ item['Autorizados Regulares'] ?? item.autorizados_regulares ?? 0 }}
                </td>
                <td class="py-3.5 px-4 text-center font-mono text-[#cbd5e1]">
                  {{ item['Autorizados Excepciones'] ?? item.autorizados_excepciones ?? 0 }}
                </td>
                <td class="py-3.5 px-4 pr-6 text-center font-mono text-[#cbd5e1]">
                  {{ item['Autorizados Residentes'] ?? item.autorizados_residentes ?? 0 }}
                </td>
              </template>

              <!-- RENDER ENTREGAS -->
              <template v-else-if="activeTab === 'deliveries'">
                <td class="py-3.5 px-4 text-center font-mono text-[#cbd5e1]">
                  {{ item['Total Autorizados'] ?? item.total_autorizados ?? 0 }}
                </td>
                <td class="py-3.5 px-4 text-center font-mono font-bold text-[#3bf4c7]">
                  {{ item['Total Entregas'] ?? item.total_entregas ?? 0 }}
                </td>
                <td class="py-3.5 px-4 text-center font-mono">
                  <span :class="getDiferenciaColor(item['Diferencia'] ?? item.diferencia)">
                    {{ item['Diferencia'] ?? item.diferencia ?? 0 }}
                  </span>
                </td>
                <td class="py-3.5 px-4 text-center font-mono text-[#cbd5e1]">
                  {{ item['Entregas Regulares'] ?? item.entregas_regulares ?? 0 }}
                </td>
                <td class="py-3.5 px-4 text-center font-mono text-[#cbd5e1]">
                  {{ item['Entregas Excepciones'] ?? item.entregas_excepciones ?? 0 }}
                </td>
                <td class="py-3.5 px-4 pr-6 text-center font-mono text-[#cbd5e1]">
                  {{ item['Entregas Residentes'] ?? item.entregas_residentes ?? 0 }}
                </td>
              </template>
            </tr>
          </template>
          <template v-else>
            <tr>
              <td colspan="7" class="text-center py-10 text-gray-400 italic">
                No se encontraron registros de resumen para la consulta seleccionada.
              </td>
            </tr>
          </template>
        </tbody>
      </table>
    </div>

    <!-- VISTA DE TARJETAS (para versión móvil) -->
    <div class="block md:hidden p-4 space-y-3">
      <template v-if="resumenData && resumenData.length > 0">
        <div 
          v-for="(item, index) in resumenData" 
          :key="index" 
          class="bg-[#051614] border border-[#164e4b] rounded-xl p-4 shadow-md space-y-3"
        >
          <div class="flex justify-between items-center border-b border-[#164e4b]/60 pb-2">
            <span class="text-xs font-bold uppercase text-[#3bf4c7]">Criterio / Grupo</span>
            <h4 class="text-white font-bold text-sm m-0">{{ getGrupoText(item) }}</h4>
          </div>

          <!-- TARJETA SOLICITUDES -->
          <div v-if="activeTab === 'requests'" class="grid grid-cols-2 gap-2 text-xs">
            <div>
              <span class="text-[#94a3b8] block">Regulares:</span>
              <span class="text-white font-mono">{{ item['Totales Regulares'] ?? item.total_regulares ?? item.totales_regulares ?? 0 }}</span>
            </div>
            <div>
              <span class="text-[#94a3b8] block">Excepciones:</span>
              <span class="text-white font-mono">{{ item['Totales Excepciones'] ?? item.total_excepciones ?? item.totales_excepciones ?? 0 }}</span>
            </div>
            <div>
              <span class="text-[#94a3b8] block">Residentes:</span>
              <span class="text-white font-mono">{{ item['Totales Residentes'] ?? item.total_residentes ?? item.totales_residentes ?? 0 }}</span>
            </div>
            <div class="col-span-2 pt-2 border-t border-[#164e4b]/40 flex justify-between items-center">
              <span class="text-gray-300 font-bold">Total Solicitudes:</span>
              <span class="text-[#3bf4c7] font-mono font-bold text-base">{{ item['Total Solicitudes'] ?? item.total_solicitudes ?? 0 }}</span>
            </div>
          </div>

          <!-- TARJETA AUTORIZACIONES -->
          <div v-else-if="activeTab === 'authorizations'" class="grid grid-cols-2 gap-2 text-xs">
            <div>
              <span class="text-[#94a3b8] block">Total Pedidos:</span>
              <span class="text-white font-mono">{{ item['Total Pedidos'] ?? item.total_pedidos ?? 0 }}</span>
            </div>
            <div>
              <span class="text-[#94a3b8] block">Total Autorizados:</span>
              <span class="text-[#3bf4c7] font-mono font-bold">{{ item['Total Autorizados'] ?? item.total_autorizados ?? 0 }}</span>
            </div>
            <div>
              <span class="text-[#94a3b8] block">Diferencia:</span>
              <span :class="getDiferenciaColor(item['Diferencia'] ?? item.diferencia)" class="font-mono font-bold">
                {{ item['Diferencia'] ?? item.diferencia ?? 0 }}
              </span>
            </div>
            <div>
              <span class="text-[#94a3b8] block">Regulares:</span>
              <span class="text-white font-mono">{{ item['Autorizados Regulares'] ?? item.autorizados_regulares ?? 0 }}</span>
            </div>
            <div>
              <span class="text-[#94a3b8] block">Excepciones:</span>
              <span class="text-white font-mono">{{ item['Autorizados Excepciones'] ?? item.autorizados_excepciones ?? 0 }}</span>
            </div>
            <div>
              <span class="text-[#94a3b8] block">Residentes:</span>
              <span class="text-white font-mono">{{ item['Autorizados Residentes'] ?? item.autorizados_residentes ?? 0 }}</span>
            </div>
          </div>

          <!-- TARJETA ENTREGAS -->
          <div v-else-if="activeTab === 'deliveries'" class="grid grid-cols-2 gap-2 text-xs">
            <div>
              <span class="text-[#94a3b8] block">Total Autorizados:</span>
              <span class="text-white font-mono">{{ item['Total Autorizados'] ?? item.total_autorizados ?? 0 }}</span>
            </div>
            <div>
              <span class="text-[#94a3b8] block">Total Entregas:</span>
              <span class="text-[#3bf4c7] font-mono font-bold">{{ item['Total Entregas'] ?? item.total_entregas ?? 0 }}</span>
            </div>
            <div>
              <span class="text-[#94a3b8] block">Diferencia:</span>
              <span :class="getDiferenciaColor(item['Diferencia'] ?? item.diferencia)" class="font-mono font-bold">
                {{ item['Diferencia'] ?? item.diferencia ?? 0 }}
              </span>
            </div>
            <div>
              <span class="text-[#94a3b8] block">Regulares:</span>
              <span class="text-white font-mono">{{ item['Entregas Regulares'] ?? item.entregas_regulares ?? 0 }}</span>
            </div>
            <div>
              <span class="text-[#94a3b8] block">Excepciones:</span>
              <span class="text-white font-mono">{{ item['Entregas Excepciones'] ?? item.entregas_excepciones ?? 0 }}</span>
            </div>
            <div>
              <span class="text-[#94a3b8] block">Residentes:</span>
              <span class="text-white font-mono">{{ item['Entregas Residentes'] ?? item.entregas_residentes ?? 0 }}</span>
            </div>
          </div>
        </div>
      </template>
      <template v-else>
        <div class="text-center py-6 text-gray-400 text-sm italic">
          No se encontraron registros de resumen.
        </div>
      </template>
    </div>
  </div>
</template>

<script setup>
defineProps({
  activeTab: { type: String, required: true },
  resumenData: { type: Array, default: () => [] }
});

const getGrupoText = (item) => {
  if (!item) return 'General';
  return item.Grupo ?? item.grupo ?? item.nombre ?? item.criterio ?? 'General';
};

const getDiferenciaColor = (diff) => {
  const val = Number(diff) || 0;
  if (val < 0) return 'text-red-400 font-bold';
  if (val > 0) return 'text-amber-400 font-bold';
  return 'text-emerald-400 font-bold';
};
</script>
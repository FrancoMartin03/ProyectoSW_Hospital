<!-- src/modules/personnel/PersonnelDetailModal.vue -->
<template>
  <Teleport to="body">
    <Transition name="modal-fade">
      <div v-if="isOpen" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md overflow-y-auto">
        
        <!-- Contenedor del Modal de Vista -->
        <div class="bg-[#0d3330] border border-[#164e4b] rounded-3xl shadow-2xl w-full max-w-lg overflow-hidden text-[#e2e8f0] transform transition-all my-8">
          
          <!-- Header  -->
          <header class="py-5 px-7 bg-[#092b27] border-b border-[#164e4b] flex justify-between items-center">
            <div class="flex items-center gap-3">
              <div class="w-10 h-10 rounded-2xl bg-[#134642] border border-[#164e4b] text-[#3bf4c7] flex items-center justify-center shadow-inner">
                <i class="bi bi-person-badge-fill text-lg"></i>
              </div>
              <div>
                <h3 class="text-white font-bold text-lg tracking-tight m-0">Información de Personal</h3>
                <p class="text-xs text-gray-300 m-0">Información detallada del registro</p>
              </div>
            </div>
            <button type="button" class="w-9 h-9 rounded-xl bg-[#051614] border border-[#164e4b] text-gray-400 hover:text-white hover:border-[#3bf4c7] transition-all flex items-center justify-center cursor-pointer" @click="close">
              <i class="bi bi-x-lg"></i>
            </button>
          </header>

          <!-- Cuerpo Principal -->
          <div class="p-8 space-y-6">
            
            <!-- Perfil  -->
            <div class="text-center space-y-3 bg-[#061c1a]/60 border border-[#164e4b]/50 p-6 rounded-3xl relative overflow-hidden">
              <div class="absolute -right-6 -bottom-6 w-28 h-28 bg-[#3bf4c7]/5 rounded-full blur-2xl pointer-events-none"></div>
              
              <div class="rounded-3xl w-20 h-20 bg-gradient-to-br from-[#3bf4c7] to-[#14b8a6] text-[#051614] font-black text-3xl inline-flex items-center justify-center shadow-lg shadow-[#3bf4c7]/10 tracking-wider">
                {{ initials }}
              </div>
              
              <div class="space-y-1">
                <h4 class="text-white font-bold text-xl tracking-tight m-0">{{ persona?.nombreCompleto }}</h4>
                <span class="inline-block px-3 py-1 rounded-full text-xs font-semibold bg-[#134642] text-[#3bf4c7] border border-[#164e4b]">
                  {{ persona?.tipoPersona || 'Personal General' }}
                </span>
              </div>
            </div>

            <!-- Panel de Atributos Detallados -->
            <div class="bg-[#051614] border border-[#164e4b] rounded-2xl p-5 space-y-4">
              
              <div class="flex justify-between items-center pb-3 border-b border-[#164e4b]/50">
                <span class="text-xs font-bold uppercase tracking-wider text-gray-400 flex items-center gap-2">
                  <i class="bi bi-card-heading text-[#3bf4c7]"></i> DNI de Identidad
                </span>
                <span class="text-white font-mono font-bold tracking-wider text-sm">{{ persona?.dni }}</span>
              </div>

              <div class="flex justify-between items-center pb-3 border-b border-[#164e4b]/50">
                <span class="text-xs font-bold uppercase tracking-wider text-gray-400 flex items-center gap-2">
                  <i class="bi bi-hospital text-[#3bf4c7]"></i> Sector Asignado
                </span>
                <span class="text-white font-medium text-sm">{{ persona?.sector }}</span>
              </div>

              <div class="flex justify-between items-center pb-3 border-b border-[#164e4b]/50">
                <span class="text-xs font-bold uppercase tracking-wider text-gray-400 flex items-center gap-2">
                  <i class="bi bi-cup-hot text-[#3bf4c7]"></i> Tipo de Menú
                </span>
                <span class="text-white font-medium text-sm">{{ persona?.tipoMenu || '-' }}</span>
              </div>

              <div class="flex justify-between items-center pt-1">
                <span class="text-xs font-bold uppercase tracking-wider text-gray-400 flex items-center gap-2">
                  <i class="bi bi-activity text-[#3bf4c7]"></i> Estado Operativo
                </span>
                <span class="inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-bold shadow-sm" :class="persona?.activo ? 'bg-emerald-950/80 text-emerald-400 border border-emerald-800' : 'bg-red-950/80 text-red-400 border border-red-800'">
                  <span class="w-1.5 h-1.5 rounded-full" :class="persona?.activo ? 'bg-emerald-400 animate-pulse' : 'bg-red-400'"></span>
                  {{ persona?.activo ? 'Activo' : 'Inactivo' }}
                </span>
              </div>

            </div>

          </div>

          <!-- Pie del Modal -->
          <footer class="py-4 px-7 bg-[#071f1d] border-t border-[#164e4b] flex justify-end">
            <button type="button" class="px-7 py-2.5 text-sm font-bold text-[#051614] bg-[#3bf4c7] rounded-xl hover:bg-[#22d3a7] transition-all cursor-pointer shadow-lg shadow-[#3bf4c7]/20 active:scale-95" @click="close">
              Cerrar
            </button>
          </footer>

        </div>

      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  isOpen: Boolean,
  persona: { type: Object, default: null }
});

const emit = defineEmits(['close']);

const initials = computed(() => {
  if (!props.persona?.nombreCompleto) return 'P';
  return props.persona.nombreCompleto
    .split(' ')
    .map(n => n[0])
    .join('')
    .substring(0, 2)
    .toUpperCase();
});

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
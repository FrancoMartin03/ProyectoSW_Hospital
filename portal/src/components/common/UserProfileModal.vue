<!-- src/components/common/UserProfileModal.vue -->
<template>
  <div v-if="isOpen" class="fixed inset-0 bg-black/75 backdrop-blur-xs flex items-center justify-center z-50 p-4 transition-all">
    <div class="bg-[#0d3330] border border-[#164e4b] rounded-2xl w-full max-w-md p-6 shadow-2xl relative text-[#e2e8f0] overflow-hidden">
      
      <!-- Elemento decorativo de fondo -->
      <div class="absolute -top-12 -right-12 w-32 h-32 bg-[#3bf4c7]/10 rounded-full blur-2xl pointer-events-none"></div>

      <!-- CABECERA DEL MODAL -->
      <div class="flex justify-between items-center mb-6 pb-3 border-b border-[#164e4b]">
        <h3 class="text-base md:text-lg font-bold text-white flex items-center gap-2.5 m-0">
          <i class="bi bi-person-badge text-[#3bf4c7] text-xl"></i> Perfil de Usuario
        </h3>
        <button 
          @click="$emit('close')" 
          class="text-gray-400 hover:text-white w-8 h-8 rounded-lg flex items-center justify-center hover:bg-[#164e4b]/40 transition-colors cursor-pointer text-xl"
        >
          &times;
        </button>
      </div>

      <!-- CONTENIDO PRINCIPAL DEL PERFIL -->
      <div class="space-y-5">
        
        <!-- Avatar y Nombre completo destacado -->
        <div class="flex items-center gap-4 p-4 bg-[#051614]/60 border border-[#164e4b]/60 rounded-xl">
          <div class="w-14 h-14 rounded-full bg-[#3bf4c7] text-[#051614] font-black text-xl flex items-center justify-center shadow-inner shrink-0">
            {{ userInitial }}
          </div>
          <div class="overflow-hidden">
            <h4 class="text-white font-bold text-base truncate m-0">{{ userName }}</h4>
          </div>
        </div>

        <!-- Detalles en filas estilizadas -->
        <div class="space-y-2.5 text-sm">
          
          <!-- Correo electrónico -->
          <div class="flex justify-between items-center p-3 bg-[#051614]/40 border border-[#164e4b]/40 rounded-lg">
            <span class="text-[#94a3b8] flex items-center gap-2">
              <i class="bi bi-envelope text-[#3bf4c7]"></i> Correo electrónico
            </span>
            <span class="text-white font-medium text-xs truncate max-w-[200px]">
              {{ userEmail || 'N/A' }}
            </span>
          </div>

          <!-- Rol en el sistema -->
          <div class="flex justify-between items-center p-3 bg-[#051614]/40 border border-[#164e4b]/40 rounded-lg">
            <span class="text-[#94a3b8] flex items-center gap-2">
              <i class="bi bi-shield-lock text-[#3bf4c7]"></i> Rol en el sistema
            </span>
            <span class="px-2.5 py-1 bg-[#3bf4c7]/15 text-[#3bf4c7] border border-[#3bf4c7]/30 rounded-md text-xs font-bold tracking-wide">
              {{ userRole }}
            </span>
          </div>

          <!-- Sector asignado (Si existe) -->
          <div v-if="userSector" class="flex justify-between items-center p-3 bg-[#051614]/40 border border-[#164e4b]/40 rounded-lg">
            <span class="text-[#94a3b8] flex items-center gap-2">
              <i class="bi bi-building text-[#3bf4c7]"></i> Sector asignado
            </span>
            <span class="text-white font-medium text-xs">
              {{ userSector }}
            </span>
          </div>

        </div>

      </div>

      <!-- PIE DE PAGINA / ACCIÓN -->
      <div class="mt-8 pt-4 border-t border-[#164e4b] flex justify-end">
        <button 
          @click="$emit('close')" 
          class="w-full sm:w-auto bg-[#3bf4c7] text-[#051614] font-bold px-5 py-2.5 rounded-xl text-sm hover:bg-[#22d3a7] transition-all shadow-lg shadow-[#3bf4c7]/10 cursor-pointer"
        >
          Cerrar Ventana
        </button>
      </div>

    </div>
  </div>
</template>

<script setup>
defineProps({
  isOpen: {
    type: Boolean,
    required: true
  },
  userName: {
    type: String,
    default: 'Usuario'
  },
  userInitial: {
    type: String,
    default: 'U'
  },
  userEmail: {
    type: String,
    default: 'N/A'
  },
  userRole: {
    type: String,
    default: 'Usuario'
  },
  userSector: {
    type: String,
    default: null
  }
});

defineEmits(['close']);
</script>
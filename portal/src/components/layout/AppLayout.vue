<template>
  <div class="min-h-screen bg-[#051614] text-[#e2e8f0] flex flex-col md:flex-row font-sans selection:bg-[#3bf4c7] selection:text-[#051614] pb-16 md:pb-0">
    
    <!-- MENÚ DE NAVEGACIÓN LATERAL (DESKTOP) / INFERIOR (MÓVIL ESTILO INSTAGRAM) -->
    <aside 
      class="fixed bottom-0 left-0 right-0 z-50 bg-[#0d3330] border-t border-[#164e4b] flex flex-row items-center justify-between px-2 py-2 overflow-x-auto shadow-2xl md:static md:inset-y-0 md:w-64 lg:w-72 md:flex-col md:justify-start md:border-t-0 md:border-r md:p-5 md:overflow-y-auto [&::-webkit-scrollbar]:hidden [-ms-overflow-style:none] [scrollbar-width:none]"
      aria-label="Menú de Navegación"
    >
      <!-- HEADER DEL SIDEBAR (Solo visible en escritorio) -->
      <div class="hidden md:block text-center py-3 mb-2 w-full shrink-0">
        <router-link to="/" class="no-underline block group">
          <h5 class="text-white m-0 font-bold text-lg group-hover:text-[#3bf4c7] transition-colors">Gestión Hospital</h5>
          <small class="text-[#3bf4c7] text-xs font-medium tracking-wide">Servicio de Alimentación</small>
        </router-link>
      </div>
      <hr class="hidden md:block border-[#164e4b] opacity-40 my-2 w-full">

      <!-- ENLACES DE NAVEGACIÓN -->
      <nav class="flex flex-row md:flex-col w-full items-center md:items-stretch gap-1 md:space-y-1.5 md:overflow-y-auto [&::-webkit-scrollbar]:w-[5px] [&::-webkit-scrollbar-track]:bg-transparent [&::-webkit-scrollbar-thumb]:bg-[#164e4b] [&::-webkit-scrollbar-thumb]:rounded-full">
        
        <!-- Inicio -->
        <router-link 
          to="/" 
          class="flex flex-col md:flex-row items-center justify-center md:justify-start px-3 py-2 md:px-4 md:py-2.5 text-[#cbd5e1] text-xs md:text-sm rounded-lg no-underline transition-all hover:bg-[#164e4b]/40 hover:text-white shrink-0 min-w-[70px] md:min-w-0"
          active-class="bg-transparent md:bg-[#164e4b] text-[#3bf4c7] font-semibold shadow-none md:shadow-sm"
        >
          <i class="bi bi-house-door text-xl md:text-lg md:mr-3"></i> 
          <span class="text-[10px] md:text-sm mt-1 md:mt-0">Inicio</span>
        </router-link>

        <!-- Usuarios (Solo Administrador) -->
        <router-link 
          v-if="userRole === 'Administrador'" 
          to="/users" 
          class="flex flex-col md:flex-row items-center justify-center md:justify-start px-3 py-2 md:px-4 md:py-2.5 text-[#cbd5e1] text-xs md:text-sm rounded-lg no-underline transition-all hover:bg-[#164e4b]/40 hover:text-white shrink-0 min-w-[70px] md:min-w-0"
          active-class="bg-transparent md:bg-[#164e4b] text-[#3bf4c7] font-semibold shadow-none md:shadow-sm"
        >
          <i class="bi bi-people text-xl md:text-lg md:mr-3"></i> 
          <span class="text-[10px] md:text-sm mt-1 md:mt-0">Usuarios</span>
        </router-link>

        <!-- Autorizaciones -->
        <router-link 
          v-if="['Administrador', 'Servicio de Alimentación'].includes(userRole)" 
          to="/authorizations" 
          class="flex flex-col md:flex-row items-center justify-center md:justify-start px-3 py-2 md:px-4 md:py-2.5 text-[#cbd5e1] text-xs md:text-sm rounded-lg no-underline transition-all hover:bg-[#164e4b]/40 hover:text-white shrink-0 min-w-[70px] md:min-w-0"
          active-class="bg-transparent md:bg-[#164e4b] text-[#3bf4c7] font-semibold shadow-none md:shadow-sm"
        >
          <i class="bi bi-check2-square text-xl md:text-lg md:mr-3"></i> 
          <span class="text-[10px] md:text-sm mt-1 md:mt-0">Autorizaciones</span>
        </router-link>

        <!-- Solicitudes Autorizadas -->
        <router-link 
          v-if="['Administrador', 'Servicio de Alimentación', 'Sector Comedor'].includes(userRole)" 
          to="/meals" 
          class="flex flex-col md:flex-row items-center justify-center md:justify-start px-3 py-2 md:px-4 md:py-2.5 text-[#cbd5e1] text-xs md:text-sm rounded-lg no-underline transition-all hover:bg-[#164e4b]/40 hover:text-white shrink-0 min-w-[70px] md:min-w-0"
          active-class="bg-transparent md:bg-[#164e4b] text-[#3bf4c7] font-semibold shadow-none md:shadow-sm"
        >
          <i class="bi bi-bag-check text-xl md:text-lg md:mr-3"></i> 
          <span class="text-[10px] md:text-sm mt-1 md:mt-0">Solicitudes</span>
        </router-link>

        <!-- Sectores o Servicios -->
        <router-link 
          v-if="['Administrador', 'Servicio de Alimentación', 'Sector Comedor'].includes(userRole)" 
          to="/sectors" 
          class="flex flex-col md:flex-row items-center justify-center md:justify-start px-3 py-2 md:px-4 md:py-2.5 text-[#cbd5e1] text-xs md:text-sm rounded-lg no-underline transition-all hover:bg-[#164e4b]/40 hover:text-white shrink-0 min-w-[70px] md:min-w-0"
          active-class="bg-transparent md:bg-[#164e4b] text-[#3bf4c7] font-semibold shadow-none md:shadow-sm"
        >
          <i class="bi bi-building text-xl md:text-lg md:mr-3"></i> 
          <span class="text-[10px] md:text-sm mt-1 md:mt-0">Sectores</span>
        </router-link>

        <!-- Cupos -->
        <router-link 
          v-if="['Administrador', 'Servicio de Alimentación', 'Jefe de Servicio'].includes(userRole)" 
          to="/quotas" 
          class="flex flex-col md:flex-row items-center justify-center md:justify-start px-3 py-2 md:px-4 md:py-2.5 text-[#cbd5e1] text-xs md:text-sm rounded-lg no-underline transition-all hover:bg-[#164e4b]/40 hover:text-white shrink-0 min-w-[70px] md:min-w-0"
          active-class="bg-transparent md:bg-[#164e4b] text-[#3bf4c7] font-semibold shadow-none md:shadow-sm"
        >
          <i class="bi bi-speedometer2 text-xl md:text-lg md:mr-3"></i> 
          <span class="text-[10px] md:text-sm mt-1 md:mt-0">Cupos</span>
        </router-link>

        <!-- Personal -->
        <router-link 
          v-if="['Administrador', 'Servicio de Alimentación', 'Jefe de Servicio'].includes(userRole)" 
          to="/personnel" 
          class="flex flex-col md:flex-row items-center justify-center md:justify-start px-3 py-2 md:px-4 md:py-2.5 text-[#cbd5e1] text-xs md:text-sm rounded-lg no-underline transition-all hover:bg-[#164e4b]/40 hover:text-white shrink-0 min-w-[70px] md:min-w-0"
          active-class="bg-transparent md:bg-[#164e4b] text-[#3bf4c7] font-semibold shadow-none md:shadow-sm"
        >
          <i class="bi bi-person-badge text-xl md:text-lg md:mr-3"></i> 
          <span class="text-[10px] md:text-sm mt-1 md:mt-0">Personal</span>
        </router-link>

        <!-- Pedidos (Desplegable) -->
        <div v-if="['Administrador', 'Jefe de Servicio'].includes(userRole)" class="relative group/menu shrink-0">
          <button @click="toggleMenu('requests')" class="flex flex-col md:flex-row items-center justify-center md:justify-between px-3 py-2 md:px-4 md:py-2.5 text-[#cbd5e1] text-xs md:text-sm rounded-lg transition-all hover:bg-[#164e4b]/40 hover:text-white w-full cursor-pointer min-w-[70px] md:min-w-0">
            <span class="flex flex-col md:flex-row items-center"><i class="bi bi-cart text-xl md:text-lg md:mr-3"></i> <span class="text-[10px] md:text-sm mt-1 md:mt-0">Pedidos</span></span>
            <i class="bi bi-chevron-down text-xs hidden md:inline transition-transform duration-200" :class="openMenus.requests ? 'rotate-180' : ''"></i>
          </button>
          <div v-show="openMenus.requests" class="absolute bottom-full md:bottom-auto md:relative left-0 mb-2 md:mb-0 w-48 md:w-full bg-[#0d3330] md:bg-transparent border border-[#164e4b] md:border-none rounded-xl md:rounded-none shadow-xl md:shadow-none p-2 md:pl-6 space-y-1 md:pt-1 md:border-l md:border-[#164e4b] md:ml-4 z-50">
            <router-link to="/requests/new" class="flex items-center px-3 py-2 text-[#94a3b8] text-xs rounded-md transition-all hover:bg-[#164e4b]/20 hover:text-white" active-class="text-[#3bf4c7] font-semibold">
              <i class="bi bi-plus-circle mr-2"></i> Nuevo pedido
            </router-link>
            <router-link to="/requests" class="flex items-center px-3 py-2 text-[#94a3b8] text-xs rounded-md transition-all hover:bg-[#164e4b]/20 hover:text-white" active-class="text-[#3bf4c7] font-semibold">
              <i class="bi bi-cart-check mr-2"></i> Mis pedidos
            </router-link>
          </div>
        </div>

        <!-- Entregas (Desplegable) -->
        <div v-if="['Administrador', 'Servicio de Alimentación', 'Sector Comedor'].includes(userRole)" class="relative group/menu shrink-0">
          <button @click="toggleMenu('deliveries')" class="flex flex-col md:flex-row items-center justify-center md:justify-between px-3 py-2 md:px-4 md:py-2.5 text-[#cbd5e1] text-xs md:text-sm rounded-lg transition-all hover:bg-[#164e4b]/40 hover:text-white w-full cursor-pointer min-w-[70px] md:min-w-0">
            <span class="flex flex-col md:flex-row items-center"><i class="bi bi-box-seam text-xl md:text-lg md:mr-3"></i> <span class="text-[10px] md:text-sm mt-1 md:mt-0">Entregas</span></span>
            <i class="bi bi-chevron-down text-xs hidden md:inline transition-transform duration-200" :class="openMenus.deliveries ? 'rotate-180' : ''"></i>
          </button>
          <div v-show="openMenus.deliveries" class="absolute bottom-full md:bottom-auto md:relative left-0 mb-2 md:mb-0 w-52 md:w-full bg-[#0d3330] md:bg-transparent border border-[#164e4b] md:border-none rounded-xl md:rounded-none shadow-xl md:shadow-none p-2 md:pl-6 space-y-1 md:pt-1 md:border-l md:border-[#164e4b] md:ml-4 z-50">
            <router-link to="/deliveries" class="flex items-center px-3 py-2 text-[#94a3b8] text-xs rounded-md transition-all hover:bg-[#164e4b]/20 hover:text-white" active-class="text-[#3bf4c7] font-semibold">
              <i class="bi bi-box-seam mr-2"></i> Listar Entregas
            </router-link>
            <router-link to="/deliveries/register" class="flex items-center px-3 py-2 text-[#94a3b8] text-xs rounded-md transition-all hover:bg-[#164e4b]/20 hover:text-white" active-class="text-[#3bf4c7] font-semibold">
              <i class="bi bi-person-check mr-2"></i> Registrar
            </router-link>
            <router-link to="/deliveries/summary" class="flex items-center px-3 py-2 text-[#94a3b8] text-xs rounded-md transition-all hover:bg-[#164e4b]/20 hover:text-white" active-class="text-[#3bf4c7] font-semibold">
              <i class="bi bi-bar-chart-line mr-2"></i> Resumen
            </router-link>
          </div>
        </div>

        <!-- Menús -->
        <router-link 
          v-if="['Administrador', 'Servicio de Alimentación', 'Jefe de Servicio'].includes(userRole)" 
          to="/menus" 
          class="flex flex-col md:flex-row items-center justify-center md:justify-start px-3 py-2 md:px-4 md:py-2.5 text-[#cbd5e1] text-xs md:text-sm rounded-lg no-underline transition-all hover:bg-[#164e4b]/40 hover:text-white shrink-0 min-w-[70px] md:min-w-0"
          active-class="bg-transparent md:bg-[#164e4b] text-[#3bf4c7] font-semibold shadow-none md:shadow-sm"
        >
          <i class="bi bi-journal-text text-xl md:text-lg md:mr-3"></i> 
          <span class="text-[10px] md:text-sm mt-1 md:mt-0">Menús</span>
        </router-link>

        <!-- Resúmenes -->
        <router-link 
          to="/summary" 
          class="flex flex-col md:flex-row items-center justify-center md:justify-start px-3 py-2 md:px-4 md:py-2.5 text-[#cbd5e1] text-xs md:text-sm rounded-lg no-underline transition-all hover:bg-[#164e4b]/40 hover:text-white shrink-0 min-w-[70px] md:min-w-0"
          active-class="bg-transparent md:bg-[#164e4b] text-[#3bf4c7] font-semibold shadow-none md:shadow-sm"
        >
          <i class="bi bi-clipboard-check text-xl md:text-lg md:mr-3"></i> 
          <span class="text-[10px] md:text-sm mt-1 md:mt-0">Resumenes</span>
        </router-link>

      </nav>
    </aside>

    <!-- CONTENIDO PRINCIPAL Y BARRA SUPERIOR -->
    <div class="flex-1 flex flex-col min-w-0 overflow-hidden">
      
      <!-- BARRA SUPERIOR (TOPBAR) -->
      <header class="bg-[#092320] border-b border-[#164e4b] px-6 py-4 flex justify-between items-center z-30 shrink-0 shadow-sm">
        <div class="flex items-center gap-4">
          <h4 class="text-white font-semibold text-lg md:text-xl m-0 tracking-tight">{{ pageTitle }}</h4>
        </div>
        
        <!-- Menú de cuenta de usuario / Dropdown -->
        <div class="relative" ref="dropdownRef">
          <button 
            @click="isUserDropdownOpen = !isUserDropdownOpen"
            class="flex items-center gap-3 text-white group cursor-pointer bg-transparent border-0 p-1 rounded-lg hover:bg-[#0d3330] transition-colors"
          >
            <div class="w-9 h-9 md:w-10 md:h-10 rounded-full bg-[#3bf4c7] text-[#051614] font-bold flex items-center justify-center shadow-inner shrink-0 text-sm">
              {{ userInitial }}
            </div>
            <div class="hidden sm:block text-left">
              <span class="font-bold block text-white text-sm leading-tight group-hover:text-[#3bf4c7] transition-colors">{{ userName }}</span>
              <small class="text-[#3bf4c7] text-xs opacity-90">{{ userRole }}</small>
            </div>
            <i class="bi bi-chevron-down text-xs ml-1 text-gray-400 group-hover:text-white transition-colors"></i>
          </button>

          <!-- Dropdown Menu Content -->
          <div 
            v-if="isUserDropdownOpen"
            class="absolute right-0 mt-2 w-56 bg-[#0d3330] border border-[#164e4b] rounded-xl shadow-2xl py-1.5 z-50"
          >
            <button 
              @click="openProfileModal(); isUserDropdownOpen = false;"
              class="w-full text-left px-4 py-2.5 text-sm text-white hover:bg-[#164e4b]/50 flex items-center transition-colors cursor-pointer"
            >
              <i class="bi bi-person text-[#3bf4c7] mr-2.5 text-base"></i> Ver Perfil
            </button>
            <div class="h-px bg-[#164e4b] my-1 opacity-50"></div>
            <button 
              @click="handleLogout"
              class="w-full text-left px-4 py-2.5 text-sm text-red-400 hover:bg-red-950/40 flex items-center transition-colors cursor-pointer font-medium"
            >
              <i class="bi bi-box-arrow-right mr-2.5 text-base"></i> Cerrar Sesión
            </button>
          </div>
        </div>
      </header>

      <!-- VISTA DINÁMICA DE CADA PÁGINA -->
      <main class="flex-1 overflow-y-auto p-4 md:p-6 bg-[#051614]">
        <router-view />
      </main>

    </div>

    <!-- MODAL DE PERFIL -->
    <div v-if="isProfileModalOpen" class="fixed inset-0 bg-black/70 flex items-center justify-center z-50 p-4">
      <div class="bg-[#0d3330] border border-[#164e4b] rounded-2xl w-full max-w-md p-6 shadow-2xl relative text-[#e2e8f0]">
        <div class="flex justify-between items-center mb-4 pb-2 border-b border-[#164e4b]">
          <h3 class="text-lg font-bold text-white flex items-center gap-2">
            <i class="bi bi-person-circle text-[#3bf4c7]"></i> Perfil de Usuario
          </h3>
          <button @click="isProfileModalOpen = false" class="text-gray-400 hover:text-white text-xl cursor-pointer">&times;</button>
        </div>
        <div class="space-y-3 text-sm">
          <p><strong>Nombre completo:</strong> {{ userName }}</p>
          <p><strong>Correo electrónico:</strong> {{ authStore.user?.email || 'N/A' }}</p>
          <p><strong>Rol en el sistema:</strong> <span class="px-2 py-0.5 bg-[#3bf4c7]/20 text-[#3bf4c7] rounded text-xs font-bold">{{ userRole }}</span></p>
          <p v-if="authStore.user?.sector"><strong>Sector:</strong> {{ authStore.user.sector.nombre }}</p>
        </div>
        <div class="mt-6 flex justify-end">
          <button @click="isProfileModalOpen = false" class="bg-[#3bf4c7] text-[#051614] font-semibold px-4 py-2 rounded-lg text-sm hover:bg-[#22d3a7] transition-colors cursor-pointer">
            Cerrar
          </button>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { useAuthStore } from '../../stores/authStore';

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();

const isUserDropdownOpen = ref(false);
const isProfileModalOpen = ref(false);
const dropdownRef = ref(null);

const openMenus = ref({
  requests: false,
  deliveries: false,
  settings: false
});

const toggleMenu = (menu) => {
  openMenus.value[menu] = !openMenus.value[menu];
};

const pageTitle = computed(() => route.meta.title || 'Panel Principal');
const userName = computed(() => authStore.user?.nombre || authStore.user?.nombre_completo || 'Usuario');
const userInitial = computed(() => userName.value.charAt(0).toUpperCase());
const userRole = computed(() => authStore.userRole || 'Usuario');

const openProfileModal = () => {
  isProfileModalOpen.value = true;
};

const handleLogout = async () => {
  await authStore.logout();
  router.push('/login');
};

const handleClickOutside = (event) => {
  if (dropdownRef.value && !dropdownRef.value.contains(event.target)) {
    isUserDropdownOpen.value = false;
  }
};

onMounted(() => {
  document.addEventListener('click', handleClickOutside);
});

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside);
});
</script>
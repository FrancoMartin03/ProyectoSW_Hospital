<template>
  <div 
    @mousemove="handleMouseMove"
    class="min-h-screen w-full bg-hospital-primary text-hospital-text flex flex-col md:flex-row font-sans selection:bg-hospital-accent selection:text-hospital-on-accent pb-16 md:pb-0 relative overflow-hidden"
  >    
    <!-- FONDO INTERACTIVO  -->
    <div class="absolute inset-0 app-grid pointer-events-none z-0"></div>
    <div 
      class="pointer-events-none fixed inset-0 transition-opacity duration-300 z-0"
      :style="{
        background: `radial-gradient(600px circle at ${mouseX}px ${mouseY}px, var(--spotlight), transparent 40%)`
      }"
    ></div>
    <div class="absolute top-10 left-10 w-72 h-72 bg-hospital-accent/10 rounded-full blur-[100px] pointer-events-none animate-float-slow z-0"></div>
    <div class="absolute bottom-10 right-10 w-96 h-96 bg-hospital-border/40 rounded-full blur-[120px] pointer-events-none animate-float-reverse z-0"></div>

    <!-- CONTENIDO PRINCIPAL Y SIDEBAR -->
    <aside 
      class="app-aside fixed bottom-0 left-0 right-0 z-50 bg-hospital-secondary/90 backdrop-blur-md border-t border-hospital-border flex flex-row items-center justify-between px-2 py-2 overflow-x-auto shadow-2xl md:static md:inset-y-0 md:w-64 md:shrink-0 md:flex-col md:justify-start md:border-t-0 md:border-r md:p-5 md:overflow-y-auto [&::-webkit-scrollbar]:hidden [-ms-overflow-style:none] [scrollbar-width:none]"
      aria-label="Menú de Navegación"
    >
      <!-- HEADER DEL SIDEBAR  -->
      <div class="hidden md:flex flex-col items-center text-center py-4 mb-3 w-full shrink-0">
        <router-link :to="{ name: 'home' }" class="no-underline group flex flex-col items-center">
          
          <!-- LOGO SVG ANIMADO -->
          <div class="logo-box w-20 h-20 mb-3 flex items-center justify-center rounded-2xl bg-hospital-primary/60 border border-hospital-border shadow-lg group-hover:border-hospital-accent/50 transition-colors overflow-hidden p-2">
            <Transition name="logo-swap" mode="out-in">
              <img :key="isDarkTheme ? 'dark' : 'light'" :src="hospitalLogo" alt="Logo Gestión Hospital" class="w-full h-full object-contain" />
            </Transition>
          </div>

          <small class="logo-caption text-hospital-accent text-xs font-medium tracking-wide">Servicio <br> Alimentación</small>
        </router-link>
      </div>
      <hr class="hidden md:block border-hospital-border opacity-40 my-2 w-full">

      <!-- ENLACES DE NAVEGACIÓN -->
      <nav class="flex flex-row md:flex-col w-full items-center md:items-stretch gap-1 md:space-y-1.5 md:overflow-y-auto [&::-webkit-scrollbar]:w-[5px] [&::-webkit-scrollbar-track]:bg-transparent [&::-webkit-scrollbar-thumb]:bg-hospital-border [&::-webkit-scrollbar-thumb]:rounded-full">
        
        <!-- Inicio -->
        <router-link 
          :to="{ name: 'home' }" 
          class="nav-link relative flex flex-col md:flex-row items-center justify-center md:justify-start px-3 py-2 md:px-4 md:py-2.5 text-hospital-subtle text-xs md:text-sm rounded-lg no-underline transition-all hover:bg-hospital-border/40 hover:text-hospital-strong shrink-0 min-w-[70px] md:min-w-0"
          active-class="nav-active bg-transparent md:bg-hospital-soft text-hospital-accent font-semibold shadow-none md:shadow-sm"
        >
          <i class="bi bi-house-door text-xl md:text-lg md:mr-3"></i> 
          <span class="text-[10px] md:text-sm mt-1 md:mt-0">Inicio</span>
        </router-link>

        <!-- Autorizaciones (Servicio de Alimentación) -->
        <router-link 
          v-if="['Servicio de Alimentación'].includes(userRole)" 
          to="/authorizations" 
          class="nav-link relative flex flex-col md:flex-row items-center justify-center md:justify-start px-3 py-2 md:px-4 md:py-2.5 text-hospital-subtle text-xs md:text-sm rounded-lg no-underline transition-all hover:bg-hospital-border/40 hover:text-hospital-strong shrink-0 min-w-[70px] md:min-w-0"
          active-class="nav-active bg-transparent md:bg-hospital-soft text-hospital-accent font-semibold shadow-none md:shadow-sm"
        >
          <i class="bi bi-check2-square text-xl md:text-lg md:mr-3"></i> 
          <span class="text-[10px] md:text-sm mt-1 md:mt-0">Autorizaciones</span>
        </router-link>

        <!-- Solicitudes Autorizadas (Servicio de Alimentación, Sector Comedor) -->
        <router-link 
          v-if="['Servicio de Alimentación', 'Sector Comedor'].includes(userRole)" 
          to="/meals" 
          class="nav-link relative flex flex-col md:flex-row items-center justify-center md:justify-start px-3 py-2 md:px-4 md:py-2.5 text-hospital-subtle text-xs md:text-sm rounded-lg no-underline transition-all hover:bg-hospital-border/40 hover:text-hospital-strong shrink-0 min-w-[70px] md:min-w-0"
          active-class="nav-active bg-transparent md:bg-hospital-soft text-hospital-accent font-semibold shadow-none md:shadow-sm"
        >
          <i class="bi bi-bag-check text-xl md:text-lg md:mr-3"></i> 
          <span class="text-[10px] md:text-sm mt-1 md:mt-0">Solicitudes</span>
        </router-link>

        <!-- Sectores o Servicios (Servicio de Alimentación, Sector Comedor) -->
        <router-link 
          v-if="['Servicio de Alimentación', 'Sector Comedor'].includes(userRole)" 
          to="/sectors" 
          class="nav-link relative flex flex-col md:flex-row items-center justify-center md:justify-start px-3 py-2 md:px-4 md:py-2.5 text-hospital-subtle text-xs md:text-sm rounded-lg no-underline transition-all hover:bg-hospital-border/40 hover:text-hospital-strong shrink-0 min-w-[70px] md:min-w-0"
          active-class="nav-active bg-transparent md:bg-hospital-soft text-hospital-accent font-semibold shadow-none md:shadow-sm"
        >
          <i class="bi bi-building text-xl md:text-lg md:mr-3"></i> 
          <span class="text-[10px] md:text-sm mt-1 md:mt-0">Sectores</span>
        </router-link>

        <!-- Cupos (Servicio de Alimentación, Jefe de Servicio) -->
        <router-link 
          v-if="['Servicio de Alimentación', 'Jefe de Servicio'].includes(userRole)" 
          to="/quotas" 
          class="nav-link relative flex flex-col md:flex-row items-center justify-center md:justify-start px-3 py-2 md:px-4 md:py-2.5 text-hospital-subtle text-xs md:text-sm rounded-lg no-underline transition-all hover:bg-hospital-border/40 hover:text-hospital-strong shrink-0 min-w-[70px] md:min-w-0"
          active-class="nav-active bg-transparent md:bg-hospital-soft text-hospital-accent font-semibold shadow-none md:shadow-sm"
        >
          <i class="bi bi-speedometer2 text-xl md:text-lg md:mr-3"></i> 
          <span class="text-[10px] md:text-sm mt-1 md:mt-0">Cupos</span>
        </router-link>

        <!-- Personal (Servicio de Alimentación, Jefe de Servicio) -->
        <router-link 
          v-if="['Servicio de Alimentación', 'Jefe de Servicio'].includes(userRole)" 
          to="/personnel" 
          class="nav-link relative flex flex-col md:flex-row items-center justify-center md:justify-start px-3 py-2 md:px-4 md:py-2.5 text-hospital-subtle text-xs md:text-sm rounded-lg no-underline transition-all hover:bg-hospital-border/40 hover:text-hospital-strong shrink-0 min-w-[70px] md:min-w-0"
          active-class="nav-active bg-transparent md:bg-hospital-soft text-hospital-accent font-semibold shadow-none md:shadow-sm"
        >
          <i class="bi bi-person-badge text-xl md:text-lg md:mr-3"></i> 
          <span class="text-[10px] md:text-sm mt-1 md:mt-0">Personal</span>
        </router-link>

        <!-- Pedidos (Desplegable) (Jefe de Servicio) -->
        <div v-if="['Jefe de Servicio'].includes(userRole)" class="relative group/menu shrink-0">
          <button @click="toggleMenu('requests')" class="nav-link relative flex flex-col md:flex-row items-center justify-center md:justify-between px-3 py-2 md:px-4 md:py-2.5 text-hospital-subtle text-xs md:text-sm rounded-lg transition-all hover:bg-hospital-border/40 hover:text-hospital-strong w-full cursor-pointer min-w-[70px] md:min-w-0">
            <span class="flex flex-col md:flex-row items-center"><i class="bi bi-cart text-xl md:text-lg md:mr-3"></i> <span class="text-[10px] md:text-sm mt-1 md:mt-0">Pedidos</span></span>
            <i class="bi bi-chevron-down text-xs hidden md:inline transition-transform duration-200" :class="openMenus.requests ? 'rotate-180' : ''"></i>
          </button>
          <Transition name="submenu">
          <div v-show="openMenus.requests" class="submenu absolute bottom-full md:bottom-auto md:relative left-0 mb-2 md:mb-0 w-48 md:w-full bg-hospital-secondary md:bg-transparent border border-hospital-border md:border-none rounded-xl md:rounded-none shadow-xl md:shadow-none p-2 md:pl-6 space-y-1 md:pt-1 md:border-l md:border-hospital-border md:ml-4 z-50">
            <router-link to="/requests/new" class="sub-link flex items-center px-3 py-2 text-hospital-muted text-xs rounded-md transition-all hover:bg-hospital-border/20 hover:text-hospital-strong" active-class="sub-active text-hospital-accent font-semibold">
              <i class="bi bi-plus-circle mr-2"></i> Nuevo pedido
            </router-link>
            <router-link to="/requests" class="sub-link flex items-center px-3 py-2 text-hospital-muted text-xs rounded-md transition-all hover:bg-hospital-border/20 hover:text-hospital-strong" active-class="sub-active text-hospital-accent font-semibold">
              <i class="bi bi-cart-check mr-2"></i> Mis pedidos
            </router-link>
          </div>
          </Transition>
        </div>

        <!-- Entregas (Desplegable) (Servicio de Alimentación, Sector Comedor) -->
        <div v-if="['Servicio de Alimentación', 'Sector Comedor'].includes(userRole)" class="relative group/menu shrink-0">
          <button @click="toggleMenu('deliveries')" class="nav-link relative flex flex-col md:flex-row items-center justify-center md:justify-between px-3 py-2 md:px-4 md:py-2.5 text-hospital-subtle text-xs md:text-sm rounded-lg transition-all hover:bg-hospital-border/40 hover:text-hospital-strong w-full cursor-pointer min-w-[70px] md:min-w-0">
            <span class="flex flex-col md:flex-row items-center"><i class="bi bi-box-seam text-xl md:text-lg md:mr-3"></i> <span class="text-[10px] md:text-sm mt-1 md:mt-0">Entregas</span></span>
            <i class="bi bi-chevron-down text-xs hidden md:inline transition-transform duration-200" :class="openMenus.deliveries ? 'rotate-180' : ''"></i>
          </button>
          <Transition name="submenu">
          <div v-show="openMenus.deliveries" class="submenu absolute bottom-full md:bottom-auto md:relative left-0 mb-2 md:mb-0 w-52 md:w-full bg-hospital-secondary md:bg-transparent border border-hospital-border md:border-none rounded-xl md:rounded-none shadow-xl md:shadow-none p-2 md:pl-6 space-y-1 md:pt-1 md:border-l md:border-hospital-border md:ml-4 z-50">
            <router-link to="/deliveries" class="sub-link flex items-center px-3 py-2 text-hospital-muted text-xs rounded-md transition-all hover:bg-hospital-border/20 hover:text-hospital-strong" active-class="sub-active text-hospital-accent font-semibold">
              <i class="bi bi-box-seam mr-2"></i> Listar Entregas
            </router-link>
            <router-link to="/deliveries/register" class="sub-link flex items-center px-3 py-2 text-hospital-muted text-xs rounded-md transition-all hover:bg-hospital-border/20 hover:text-hospital-strong" active-class="sub-active text-hospital-accent font-semibold">
              <i class="bi bi-person-check mr-2"></i> Registrar
            </router-link>
            <router-link to="/deliveries/summary" class="sub-link flex items-center px-3 py-2 text-hospital-muted text-xs rounded-md transition-all hover:bg-hospital-border/20 hover:text-hospital-strong" active-class="sub-active text-hospital-accent font-semibold">
              <i class="bi bi-bar-chart-line mr-2"></i> Resumen
            </router-link>
          </div>
          </Transition>
        </div>

        <!-- Menús (Servicio de Alimentación, Jefe de Servicio) -->
        <router-link 
          v-if="['Servicio de Alimentación', 'Jefe de Servicio'].includes(userRole)" 
          to="/menus" 
          class="nav-link relative flex flex-col md:flex-row items-center justify-center md:justify-start px-3 py-2 md:px-4 md:py-2.5 text-hospital-subtle text-xs md:text-sm rounded-lg no-underline transition-all hover:bg-hospital-border/40 hover:text-hospital-strong shrink-0 min-w-[70px] md:min-w-0"
          active-class="nav-active bg-transparent md:bg-hospital-soft text-hospital-accent font-semibold shadow-none md:shadow-sm"
        >
          <i class="bi bi-journal-text text-xl md:text-lg md:mr-3"></i> 
          <span class="text-[10px] md:text-sm mt-1 md:mt-0">Menús</span>
        </router-link>

        <!-- Resúmenes -->
        <router-link 
          to="/summary" 
          class="nav-link relative flex flex-col md:flex-row items-center justify-center md:justify-start px-3 py-2 md:px-4 md:py-2.5 text-hospital-subtle text-xs md:text-sm rounded-lg no-underline transition-all hover:bg-hospital-border/40 hover:text-hospital-strong shrink-0 min-w-[70px] md:min-w-0"
          active-class="nav-active bg-transparent md:bg-hospital-soft text-hospital-accent font-semibold shadow-none md:shadow-sm"
        >
          <i class="bi bi-clipboard-check text-xl md:text-lg md:mr-3"></i> 
          <span class="text-[10px] md:text-sm mt-1 md:mt-0">Resumenes</span>
        </router-link>

      </nav>
    </aside>

    <!-- CONTENIDO PRINCIPAL Y BARRA SUPERIOR -->
    <div class="flex-1 flex flex-col min-w-0 overflow-hidden relative z-10">
      
      <!-- BARRA SUPERIOR (TOPBAR) -->
      <header class="topbar bg-hospital-bar/90 backdrop-blur-md border-b border-hospital-border px-6 py-4 flex justify-between items-center z-30 shrink-0 shadow-sm">
        <div class="flex items-center gap-4">
          <Transition name="title" mode="out-in">
            <h4 :key="pageTitle" class="text-hospital-strong font-semibold text-lg md:text-xl m-0 tracking-tight">{{ pageTitle }}</h4>
          </Transition>
        </div>
        
        <!-- Menú de cuenta de usuario / Dropdown -->
        <div class="relative" ref="dropdownRef">
          <button 
            @click="isUserDropdownOpen = !isUserDropdownOpen"
            class="flex items-center gap-3 text-hospital-strong group cursor-pointer bg-transparent border-0 p-1 rounded-lg hover:bg-hospital-border/40 transition-colors"
          >
            <div class="user-avatar w-9 h-9 md:w-10 md:h-10 rounded-full bg-hospital-accent text-hospital-on-accent font-bold flex items-center justify-center shadow-inner shrink-0 text-sm">
              {{ userInitial }}
            </div>
            <div class="hidden sm:block text-left">
              <span class="font-bold block text-hospital-strong text-sm leading-tight group-hover:text-hospital-accent transition-colors">{{ userName }}</span>
              <small class="text-hospital-accent text-xs opacity-90">{{ userRole }}</small>
            </div>
            <i class="bi bi-chevron-down text-xs ml-1 text-hospital-muted group-hover:text-hospital-strong transition duration-300" :class="isUserDropdownOpen ? 'rotate-180' : ''"></i>
          </button>

          <!-- Dropdown Menu Content -->
          <Transition name="dropdown">
            <div 
              v-if="isUserDropdownOpen"
              class="dropdown-menu absolute right-0 mt-2 w-56 bg-hospital-secondary border border-hospital-border rounded-xl shadow-2xl py-1.5 z-50"
            >
              <button 
                @click="openProfileModal(); isUserDropdownOpen = false;"
                class="dd-item w-full text-left px-4 py-2.5 text-sm text-hospital-strong hover:bg-hospital-border/50 flex items-center transition-colors cursor-pointer"
              >
                <i class="dd-icon bi bi-person text-hospital-accent mr-2.5 text-base"></i> Ver Perfil
              </button>
            
              <!-- Botón interactivo para  cambio de tema -->
              <button 
                @click="toggleTheme"
                type="button"
                class="dd-item w-full text-left px-4 py-2.5 text-sm text-hospital-strong hover:bg-hospital-border/50 flex items-center justify-between transition-colors cursor-pointer"
              >
                <span class="flex items-center">
                  <i 
                    class="dd-icon bi mr-2.5 text-base transition-transform duration-300"
                    :class="isDarkTheme ? 'bi-moon-stars text-hospital-accent' : 'bi-sun-fill text-amber-400'"
                  ></i>
                  <span>{{ isDarkTheme ? 'Tema Oscuro' : 'Tema Claro' }}</span>
                </span>
              
                <!-- Switch animado -->
                <span 
                  class="w-9 h-5 rounded-full p-0.5 transition-colors duration-300 flex items-center shrink-0"
                  :class="isDarkTheme ? 'bg-hospital-accent/25 border border-hospital-accent/50' : 'bg-amber-400/25 border border-amber-400/50'"
                >
                  <span 
                    class="w-3.5 h-3.5 rounded-full transition-transform duration-300 shadow-sm"
                    :class="isDarkTheme ? 'translate-x-0 bg-hospital-accent' : 'translate-x-4 bg-amber-400'"
                  ></span>
                </span>
              </button>
            
              <div class="h-px bg-hospital-border my-1 opacity-50"></div>
              <button 
                @click="handleLogout"
                class="dd-item w-full text-left px-4 py-2.5 text-sm text-red-400 light:text-red-600 hover:bg-red-950/40 light:hover:bg-red-50 flex items-center transition-colors cursor-pointer font-medium"
              >
                <i class="dd-icon bi bi-box-arrow-right mr-2.5 text-base"></i> Cerrar Sesión
              </button>
            </div>
          </Transition>
        </div>
      </header>

      <!-- VISTA DINÁMICA DE CADA PÁGINA -->
      <main class="flex-1 overflow-y-auto p-4 md:p-6 bg-transparent">
        <router-view v-slot="{ Component }">
          <Transition name="page" mode="out-in">
            <component :is="Component" :key="route.path" />
          </Transition>
        </router-view>
      </main>

    </div>

    <!-- MODAL DE PERFIL DE USUARIO -->
    <UserProfileModal 
      :is-open="isProfileModalOpen"
      :user-name="userName"
      :user-initial="userInitial"
      :user-email="authStore.user?.email"
      :user-role="userRole"
      :user-sector="userSector"
      @close="isProfileModalOpen = false"
    />

  </div>
</template>

<script setup>
import { ref, computed } from 'vue';
import { useRoute } from 'vue-router';
import { useUserMenu } from '../../composables/useUserMenu';
import UserProfileModal from '../common/UserProfileModal.vue';
import { useTheme } from '../../composables/useTheme';
import logoOscuro from '../../assets/hospital-icon-animado-oscuro.svg';
import logoClaro from '../../assets/hospital-icon-animado-claro.svg';

const route = useRoute();

const {
  isUserDropdownOpen,
  isProfileModalOpen,
  dropdownRef,
  userName,
  userInitial,
  userRole,
  userSector,
  openProfileModal,
  handleLogout,
  authStore
} = useUserMenu();

const openMenus = ref({
  requests: false,
  deliveries: false,
  settings: false
});

// Tema compartido (aplica data-theme en <html> y lo recuerda)
const { isDarkTheme, toggleTheme } = useTheme();

// El icono animado cambia  con el tema
const hospitalLogo = computed(() => (isDarkTheme.value ? logoOscuro : logoClaro));

const toggleMenu = (menu) => {
  openMenus.value[menu] = !openMenus.value[menu];
};

const pageTitle = computed(() => route.meta.title || 'Panel Principal');

// Coordenadas del mouse para el spotlight interactivo
const mouseX = ref(0);
const mouseY = ref(0);

const handleMouseMove = (e) => {
  mouseX.value = e.clientX;
  mouseY.value = e.clientY;
};
</script>

<style scoped>
/* Animaciones de entrada */
.app-aside { animation: asideIn 0.55s cubic-bezier(0.22, 1, 0.36, 1) backwards; }
.topbar    { animation: topbarIn 0.5s 0.1s cubic-bezier(0.22, 1, 0.36, 1) backwards; }

@keyframes asideIn {
  from { opacity: 0; transform: translateY(100%); }
  to   { opacity: 1; transform: translateY(0); }
}
@keyframes topbarIn {
  from { opacity: 0; transform: translateY(-100%); }
  to   { opacity: 1; transform: translateY(0); }
}
@keyframes asideInDesktop {
  from { opacity: 0; transform: translateX(-24px); }
  to   { opacity: 1; transform: translateX(0); }
}
@media (min-width: 768px) {
  .app-aside { animation-name: asideInDesktop; }
}

.dropdown-enter-active .dd-item:nth-of-type(3) { animation-delay: 0.15s; }

/* Logo */
.logo-box { transition: transform 0.35s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.3s ease; animation: logoPop 0.7s 0.2s cubic-bezier(0.34, 1.56, 0.64, 1) backwards; }
.group:hover .logo-box { transform: scale(1.06); box-shadow: 0 8px 24px color-mix(in srgb, var(--accent) 18%, transparent); }
.group:active .logo-box { transform: scale(0.97); }
.logo-caption { display: inline-block; transition: transform 0.3s ease; animation: fadeUp 0.5s 0.4s ease backwards; }
.group:hover .logo-caption { transform: translateY(1px); }
@keyframes logoPop {
  from { opacity: 0; transform: scale(0.6) rotate(-8deg); }
  to   { opacity: 1; transform: scale(1) rotate(0); }
}
@keyframes fadeUp {
  from { opacity: 0; transform: translateY(6px); }
  to   { opacity: 1; transform: translateY(0); }
}

/* Enlaces del menú */
nav > * { animation: navIn 0.45s cubic-bezier(0.22, 1, 0.36, 1) backwards; }
nav > *:nth-child(1)  { animation-delay: 0.20s; }
nav > *:nth-child(2)  { animation-delay: 0.26s; }
nav > *:nth-child(3)  { animation-delay: 0.32s; }
nav > *:nth-child(4)  { animation-delay: 0.38s; }
nav > *:nth-child(5)  { animation-delay: 0.44s; }
nav > *:nth-child(6)  { animation-delay: 0.50s; }
nav > *:nth-child(7)  { animation-delay: 0.56s; }
nav > *:nth-child(8)  { animation-delay: 0.62s; }
nav > *:nth-child(n+9) { animation-delay: 0.68s; }
@keyframes navIn {
  from { opacity: 0; transform: translateY(8px); }
  to   { opacity: 1; transform: translateY(0); }
}
@keyframes navInDesktop {
  from { opacity: 0; transform: translateX(-14px); }
  to   { opacity: 1; transform: translateX(0); }
}
@media (min-width: 768px) {
  nav > * { animation-name: navInDesktop; }
}

.nav-link { transition: transform 0.2s ease, background-color 0.2s ease, color 0.2s ease; }
.nav-link:active { transform: scale(0.96); }
.nav-link .bi:not(.bi-chevron-down) { transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1); }
.nav-link:hover .bi:not(.bi-chevron-down) { transform: translateX(2px) scale(1.18) rotate(-6deg); }

.nav-active::before {
  content: '';
  position: absolute;
  top: 0;
  left: 25%;
  right: 25%;
  height: 2px;
  border-radius: 9999px;
  background: var(--accent);
  animation: barX 0.35s cubic-bezier(0.22, 1, 0.36, 1);
}
.nav-active .bi:not(.bi-chevron-down) { animation: activePop 0.45s cubic-bezier(0.34, 1.56, 0.64, 1); }
@keyframes barX {
  from { transform: scaleX(0); }
  to   { transform: scaleX(1); }
}
@keyframes barY {
  from { transform: scaleY(0); }
  to   { transform: scaleY(1); }
}
@keyframes activePop {
  0%   { transform: scale(0.7); }
  100% { transform: scale(1); }
}
@media (min-width: 768px) {
  .nav-active::before {
    top: 18%;
    bottom: 18%;
    left: 0;
    right: auto;
    width: 3px;
    height: auto;
    animation-name: barY;
  }
}

/* Submenús */
.submenu-enter-active { transition: opacity 0.22s ease, transform 0.25s cubic-bezier(0.22, 1, 0.36, 1); }
.submenu-leave-active { transition: opacity 0.15s ease, transform 0.15s ease; }
.submenu-enter-from,
.submenu-leave-to { opacity: 0; transform: translateY(8px); }
@media (min-width: 768px) {
  .submenu-enter-from,
  .submenu-leave-to { transform: translateY(-6px); }
}
.submenu-enter-active .sub-link { animation: subIn 0.3s cubic-bezier(0.22, 1, 0.36, 1) backwards; }
.submenu-enter-active .sub-link:nth-child(1) { animation-delay: 0.04s; }
.submenu-enter-active .sub-link:nth-child(2) { animation-delay: 0.09s; }
.submenu-enter-active .sub-link:nth-child(3) { animation-delay: 0.14s; }
@keyframes subIn {
  from { opacity: 0; transform: translateX(-8px); }
  to   { opacity: 1; transform: translateX(0); }
}
.sub-link { transition: transform 0.2s ease, background-color 0.2s ease, color 0.2s ease; }
.sub-link .bi { display: inline-block; transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1); }
.sub-link:hover .bi { transform: translateX(2px) scale(1.2); }

/* Cambio de icono al cambiar de tema */
.logo-swap-enter-active { transition: opacity 0.25s ease, transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1); }
.logo-swap-leave-active { transition: opacity 0.12s ease, transform 0.12s ease; }
.logo-swap-enter-from { opacity: 0; transform: scale(0.8) rotate(-6deg); }
.logo-swap-leave-to   { opacity: 0; transform: scale(0.9); }

/* Título de la página */
.title-enter-active { transition: opacity 0.25s ease, transform 0.3s cubic-bezier(0.22, 1, 0.36, 1); }
.title-leave-active { transition: opacity 0.12s ease, transform 0.12s ease; }
.title-enter-from { opacity: 0; transform: translateY(8px); }
.title-leave-to   { opacity: 0; transform: translateY(-8px); }

/* Usuario */
.user-avatar { transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.3s ease; }
.group:hover .user-avatar { transform: scale(1.08); box-shadow: 0 0 0 3px color-mix(in srgb, var(--accent) 25%, transparent); }
.group:active .user-avatar { transform: scale(0.95); }

.dropdown-menu { transform-origin: top right; }
.dropdown-enter-active { transition: opacity 0.18s ease, transform 0.28s cubic-bezier(0.34, 1.4, 0.64, 1); }
.dropdown-leave-active { transition: opacity 0.12s ease, transform 0.12s ease; }
.dropdown-enter-from,
.dropdown-leave-to { opacity: 0; transform: translateY(-8px) scale(0.95); }
.dropdown-enter-active .dd-item { animation: subIn 0.3s cubic-bezier(0.22, 1, 0.36, 1) backwards; }
.dropdown-enter-active .dd-item:nth-of-type(1) { animation-delay: 0.05s; }
.dropdown-enter-active .dd-item:nth-of-type(2) { animation-delay: 0.1s; }
.dd-icon { display: inline-block; transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1); }
.dd-item:hover .dd-icon { transform: scale(1.2) translateX(2px); }

/* Transición entre páginas */
.page-enter-active { transition: opacity 0.25s ease, transform 0.3s cubic-bezier(0.22, 1, 0.36, 1); }
.page-leave-active { transition: opacity 0.12s ease; }
.page-enter-from { opacity: 0; transform: translateY(10px); }
.page-leave-to   { opacity: 0; }

/* Animaciones del fondo interactivo */
@keyframes floatSlow {
  0%, 100% { transform: translate(0, 0) scale(1); }
  50% { transform: translate(40px, -30px) scale(1.1); }
}
@keyframes floatReverse {
  0%, 100% { transform: translate(0, 0) scale(1); }
  50% { transform: translate(-45px, 35px) scale(1.06); }
}
.animate-float-slow { animation: floatSlow 10s ease-in-out infinite; }
.animate-float-reverse { animation: floatReverse 12s ease-in-out infinite; }

/* Accesibilidad */
@media (prefers-reduced-motion: reduce) {
  .app-aside, .topbar, .logo-box, .logo-caption, nav > *, .nav-active::before,
  .nav-active .bi, .submenu-enter-active .sub-link, .dropdown-enter-active .dd-item { animation: none !important; }
  .nav-link, .sub-link, .logo-box, .user-avatar, .dd-icon,
  .submenu-enter-active, .submenu-leave-active, .title-enter-active, .title-leave-active,
  .dropdown-enter-active, .dropdown-leave-active, .page-enter-active, .page-leave-active,
  .logo-swap-enter-active, .logo-swap-leave-active { transition: none; }
}
</style>
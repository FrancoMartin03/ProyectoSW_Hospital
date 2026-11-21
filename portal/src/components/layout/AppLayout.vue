<template>
  <div 
    @mousemove="handleMouseMove"
    class="min-h-screen w-full bg-hospital-primary text-hospital-text flex flex-col md:flex-row font-sans selection:bg-hospital-accent selection:text-hospital-on-accent pb-20 md:pb-0 relative overflow-hidden"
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

    <!-- BARRA DE NAVEGACIÓN -->
    <aside
      v-if="!deliveryKioskMode"
      class="app-aside fixed z-50 bg-hospital-secondary/95 backdrop-blur-md shadow-2xl transition-all duration-300 bottom-0 left-0 right-0 border-t border-hospital-border flex flex-row items-center justify-between px-2 py-2 overflow-x-auto md:inset-y-0 md:border-t-0 md:border-r md:flex-col md:justify-between md:py-5 md:overflow-y-auto [&::-webkit-scrollbar]:hidden [-ms-overflow-style:none] [scrollbar-width:none]"
      :class="isSidebarCollapsed ? 'md:w-28 md:px-3' : 'md:w-68 md:px-5'"
      aria-label="Menú de Navegación"
    >
      <!-- CONTENEDOR SUPERIOR -->
      <div class="flex flex-row md:flex-col items-center w-full md:h-full md:overflow-hidden">
        
        <!-- HEADER DEL LOGO (SOLO ESCRITORIO) -->
        <div class="hidden md:flex flex-col items-center text-center py-2 mb-3 w-full shrink-0">
          <router-link :to="{ name: 'home' }" class="no-underline group flex flex-col items-center w-full">
            <div class="logo-box w-20 h-20 mb-2 flex items-center justify-center rounded-2xl bg-hospital-primary/60 border border-hospital-border shadow-lg group-hover:border-hospital-accent/50 transition-colors shrink-0 overflow-hidden p-2">
              <Transition name="logo-swap" mode="out-in">
                <img :key="isDarkTheme ? 'dark' : 'light'" :src="hospitalLogo" alt="Logo Gestión Hospital" class="w-full h-full object-contain" />
              </Transition>
            </div>
            <small class="logo-caption text-hospital-accent text-xs font-medium tracking-wide text-center mb-1">
              Servicio <br> Alimentación
            </small>
          </router-link>
        </div>
        <hr class="hidden md:block border-hospital-border opacity-40 my-2 w-full shrink-0">

        <!-- ENLACES DE NAVEGACIÓN -->
        <nav class="desktop-nav flex flex-row md:flex-col w-full items-center md:items-stretch gap-1.5 md:space-y-1.5 md:overflow-y-auto [&::-webkit-scrollbar]:hidden [-ms-overflow-style:none] [scrollbar-width:none] md:pr-1">
          
          <!-- Inicio (Todos los roles ) -->
          <router-link 
            :to="{ name: 'home' }" 
            class="nav-link relative flex flex-col md:flex-row items-center justify-center md:px-3 py-2 md:py-3 text-hospital-subtle text-xs md:text-sm rounded-xl no-underline transition-all hover:bg-hospital-border/40 hover:text-hospital-strong shrink-0 min-w-[70px] md:min-w-0"
            :class="isSidebarCollapsed ? 'md:justify-center md:px-2' : 'md:justify-start md:px-4'"
            exact-active-class="nav-active bg-transparent md:bg-hospital-soft text-hospital-accent font-semibold shadow-none md:shadow-sm"
            :title="isSidebarCollapsed ? 'Inicio' : ''"
          >
            <i class="bi bi-house-door text-xl transition-all duration-300" :class="isSidebarCollapsed ? 'md:text-2xl' : 'md:text-xl md:mr-3.5'"></i> 
            <span class="nav-label text-[10px] md:text-sm md:font-medium mt-1 md:mt-0" :class="{ 'md:hidden': isSidebarCollapsed }">Inicio</span>
          </router-link>

          <!-- Autorizaciones (Solo Servicio de Alimentación) -->
          <router-link 
            v-if="['Servicio de Alimentación'].includes(userRole)" 
            to="/authorizations" 
            class="nav-link relative flex flex-col md:flex-row items-center justify-center md:px-3 py-2 md:py-3 text-hospital-subtle text-xs md:text-sm rounded-xl no-underline transition-all hover:bg-hospital-border/40 hover:text-hospital-strong shrink-0 min-w-[70px] md:min-w-0"
            :class="isSidebarCollapsed ? 'md:justify-center md:px-2' : 'md:justify-start md:px-4'"
            active-class="nav-active bg-transparent md:bg-hospital-soft text-hospital-accent font-semibold shadow-none md:shadow-sm"
            :title="isSidebarCollapsed ? 'Autorizaciones' : ''"
          >
            <i class="bi bi-check2-square text-xl transition-all duration-300" :class="isSidebarCollapsed ? 'md:text-2xl' : 'md:text-xl md:mr-3.5'"></i> 
            <span class="nav-label text-[10px] md:text-sm md:font-medium mt-1 md:mt-0" :class="{ 'md:hidden': isSidebarCollapsed }">Autorizaciones</span>
          </router-link>

          <!-- Almuerzos de residentes (Solo Servicio de Alimentación)-->
          <router-link
            v-if="['Servicio de Alimentación'].includes(userRole)"
            to="/resident-lunches"
            class="nav-link relative flex flex-col md:flex-row items-center justify-center md:px-3 py-2 md:py-3 text-hospital-subtle text-xs md:text-sm rounded-xl no-underline transition-all hover:bg-hospital-border/40 hover:text-hospital-strong shrink-0 min-w-[70px] md:min-w-0"
            :class="isSidebarCollapsed ? 'md:justify-center md:px-2' : 'md:justify-start md:px-4'"
            active-class="nav-active bg-transparent md:bg-hospital-soft text-hospital-accent font-semibold shadow-none md:shadow-sm"
            :title="isSidebarCollapsed ? 'Residentes' : ''"
          >
            <i class="bi bi-calendar-plus text-xl transition-all duration-300" :class="isSidebarCollapsed ? 'md:text-2xl' : 'md:text-xl md:mr-3.5'"></i>
            <span class="nav-label text-[10px] md:text-sm md:font-medium mt-1 md:mt-0" :class="{ 'md:hidden': isSidebarCollapsed }">Residentes</span>
          </router-link>

          <!-- Sectores (Servicio de Alimentación y Sector Comedor) -->
          <router-link 
            v-if="['Servicio de Alimentación', 'Sector Comedor'].includes(userRole)" 
            to="/sectors" 
            class="nav-link relative flex flex-col md:flex-row items-center justify-center md:px-3 py-2 md:py-3 text-hospital-subtle text-xs md:text-sm rounded-xl no-underline transition-all hover:bg-hospital-border/40 hover:text-hospital-strong shrink-0 min-w-[70px] md:min-w-0"
            :class="isSidebarCollapsed ? 'md:justify-center md:px-2' : 'md:justify-start md:px-4'"
            active-class="nav-active bg-transparent md:bg-hospital-soft text-hospital-accent font-semibold shadow-none md:shadow-sm"
            :title="isSidebarCollapsed ? 'Sectores' : ''"
          >
            <i class="bi bi-building text-xl transition-all duration-300" :class="isSidebarCollapsed ? 'md:text-2xl' : 'md:text-xl md:mr-3.5'"></i> 
            <span class="nav-label text-[10px] md:text-sm md:font-medium mt-1 md:mt-0" :class="{ 'md:hidden': isSidebarCollapsed }">Sectores</span>
          </router-link>

          <!-- Cupos (Servicio de Alimentación, Jefe de Servicio [solo lectura] y Sector Comedor) -->
          <router-link 
            v-if="['Servicio de Alimentación', 'Jefe de Servicio', 'Sector Comedor'].includes(userRole)" 
            to="/quotas" 
            class="nav-link relative flex flex-col md:flex-row items-center justify-center md:px-3 py-2 md:py-3 text-hospital-subtle text-xs md:text-sm rounded-xl no-underline transition-all hover:bg-hospital-border/40 hover:text-hospital-strong shrink-0 min-w-[70px] md:min-w-0"
            :class="isSidebarCollapsed ? 'md:justify-center md:px-2' : 'md:justify-start md:px-4'"
            active-class="nav-active bg-transparent md:bg-hospital-soft text-hospital-accent font-semibold shadow-none md:shadow-sm"
            :title="isSidebarCollapsed ? 'Cupos' : ''"
          >
            <i class="bi bi-speedometer2 text-xl transition-all duration-300" :class="isSidebarCollapsed ? 'md:text-2xl' : 'md:text-xl md:mr-3.5'"></i> 
            <span class="nav-label text-[10px] md:text-sm md:font-medium mt-1 md:mt-0" :class="{ 'md:hidden': isSidebarCollapsed }">Cupos</span>
          </router-link>

          <!-- Personal (Servicio de Alimentación, Jefe de Servicio y Sector Comedor)-->
          <router-link 
            v-if="['Servicio de Alimentación', 'Jefe de Servicio', 'Sector Comedor'].includes(userRole)" 
            to="/personnel" 
            class="nav-link relative flex flex-col md:flex-row items-center justify-center md:px-3 py-2 md:py-3 text-hospital-subtle text-xs md:text-sm rounded-xl no-underline transition-all hover:bg-hospital-border/40 hover:text-hospital-strong shrink-0 min-w-[70px] md:min-w-0"
            :class="isSidebarCollapsed ? 'md:justify-center md:px-2' : 'md:justify-start md:px-4'"
            active-class="nav-active bg-transparent md:bg-hospital-soft text-hospital-accent font-semibold shadow-none md:shadow-sm"
            :title="isSidebarCollapsed ? 'Personal' : ''"
          >
            <i class="bi bi-person-badge text-xl transition-all duration-300" :class="isSidebarCollapsed ? 'md:text-2xl' : 'md:text-xl md:mr-3.5'"></i> 
            <span class="nav-label text-[10px] md:text-sm md:font-medium mt-1 md:mt-0" :class="{ 'md:hidden': isSidebarCollapsed }">Personal</span>
          </router-link>

          <!-- Pedidos (Desplegable exclusivo para Jefe de Servicio) -->
          <div v-if="['Jefe de Servicio'].includes(userRole)" class="relative group/menu shrink-0 md:w-full" ref="requestsMenuRef">
            <button 
              @click.stop="toggleMenu('requests')" 
              class="nav-link relative flex flex-col md:flex-row items-center justify-center md:px-3 py-2 md:py-3 text-hospital-subtle text-xs md:text-sm rounded-xl transition-all hover:bg-hospital-border/40 hover:text-hospital-strong w-full cursor-pointer min-w-[70px] md:min-w-0"
              :class="[
                isSidebarCollapsed ? 'md:justify-center md:px-2' : 'md:justify-between md:px-4',
                route.path.startsWith('/requests')
                  ? 'nav-active bg-transparent md:bg-hospital-soft text-hospital-accent font-semibold shadow-none md:shadow-sm'
                  : openMenus.requests
                    ? 'md:text-hospital-accent md:bg-hospital-soft/60'
                    : ''
              ]"
              :title="isSidebarCollapsed ? 'Pedidos' : ''"
            >
              <span class="flex flex-col md:flex-row items-center">
                <i class="bi bi-cart text-xl transition-all duration-300" :class="[isSidebarCollapsed ? 'md:text-2xl md:mr-0' : 'md:text-xl md:mr-3.5']"></i> 
                <span class="nav-label text-[10px] md:text-sm md:font-medium mt-1 md:mt-0" :class="{ 'md:hidden': isSidebarCollapsed }">Pedidos</span>
              </span>
              <i class="bi bi-chevron-down text-xs hidden md:inline transition-transform duration-300" :class="[openMenus.requests ? 'rotate-180 text-hospital-accent' : '', { 'md:hidden': isSidebarCollapsed }]"></i>
            </button>
          
            <!-- Submenú de Escritorio -->
            <Transition name="submenu">
              <div 
                v-show="openMenus.requests" 
                class="submenu hidden md:block z-50 space-y-1 overflow-hidden"
                :class="isSidebarCollapsed 
                  ? 'md:flex md:flex-col md:items-center w-full py-1.5 mt-1 bg-hospital-primary/50 rounded-xl border border-hospital-border/60 shadow-inner' 
                  : 'w-full pl-5 pt-1.5 pb-1 border-l-2 border-hospital-accent/40 ml-4'"
              >
                <router-link 
                  to="/requests/new" 
                  style="--i: 0"
                  @click="openMenus.requests = false"
                  class="sub-link flex items-center text-hospital-strong text-xs md:text-sm rounded-lg transition-all hover:bg-hospital-border/30 hover:text-hospital-accent font-medium px-3 py-2.5" 
                  :class="[isSidebarCollapsed ? 'md:justify-center md:p-2.5 md:w-full' : '', route.name === 'request-edit' ? 'sub-active' : '']"
                  :title="isSidebarCollapsed ? 'Nuevo pedido' : ''"
                  active-class="sub-active"
                >
                  <i class="bi bi-plus-circle text-base mr-2.5" :class="isSidebarCollapsed ? 'md:text-xl md:mr-0' : ''"></i> 
                  <span :class="{ 'md:hidden': isSidebarCollapsed }">Nuevo pedido</span>
                </router-link>
              
                <router-link 
                  to="/requests" 
                  style="--i: 1"
                  @click="openMenus.requests = false"
                  class="sub-link flex items-center text-hospital-strong text-xs md:text-sm rounded-lg transition-all hover:bg-hospital-border/30 hover:text-hospital-accent font-medium px-3 py-2.5" 
                  :class="isSidebarCollapsed ? 'md:justify-center md:p-2.5 md:w-full' : ''" 
                  :title="isSidebarCollapsed ? 'Pedidos del sector' : ''"
                  active-class="sub-active"
                >
                  <i class="bi bi-cart-check text-base mr-2.5" :class="isSidebarCollapsed ? 'md:text-xl md:mr-0' : ''"></i> 
                  <span :class="{ 'md:hidden': isSidebarCollapsed }">Pedidos del sector</span>
                </router-link>
              </div>
            </Transition>
          </div>

          <!-- Entregas (Desplegable para Sector Comedor y Servicio de Alimentación) -->
          <div v-if="['Servicio de Alimentación', 'Sector Comedor'].includes(userRole)" class="relative group/menu shrink-0 md:w-full" ref="deliveriesMenuRef">
            <button 
              @click.stop="toggleMenu('deliveries')" 
              class="nav-link relative flex flex-col md:flex-row items-center justify-center md:px-3 py-2 md:py-3 text-hospital-subtle text-xs md:text-sm rounded-xl transition-all hover:bg-hospital-border/40 hover:text-hospital-strong w-full cursor-pointer min-w-[70px] md:min-w-0"
              :class="[
                isSidebarCollapsed ? 'md:justify-center md:px-2' : 'md:justify-between md:px-4',
                route.path.startsWith('/deliveries')
                  ? 'nav-active bg-transparent md:bg-hospital-soft text-hospital-accent font-semibold shadow-none md:shadow-sm'
                  : openMenus.deliveries
                    ? 'md:text-hospital-accent md:bg-hospital-soft/60'
                    : ''
              ]"
              :title="isSidebarCollapsed ? 'Entregas' : ''"
            >
              <span class="flex flex-col md:flex-row items-center">
                <i class="bi bi-box-seam text-xl transition-all duration-300" :class="[isSidebarCollapsed ? 'md:text-2xl md:mr-0' : 'md:text-xl md:mr-3.5']"></i> 
                <span class="nav-label text-[10px] md:text-sm md:font-medium mt-1 md:mt-0" :class="{ 'md:hidden': isSidebarCollapsed }">Entregas</span>
              </span>
              <i class="bi bi-chevron-down text-xs hidden md:inline transition-transform duration-300" :class="[openMenus.deliveries ? 'rotate-180 text-hospital-accent' : '', { 'md:hidden': isSidebarCollapsed }]"></i>
            </button>
            <Transition name="submenu">
            <div 
              v-show="openMenus.deliveries" 
              class="submenu hidden md:block z-50 space-y-1 overflow-hidden"
              :class="isSidebarCollapsed 
                ? 'md:flex md:flex-col md:items-center w-full py-1.5 mt-1 bg-hospital-primary/50 rounded-xl border border-hospital-border/60 shadow-inner' 
                : 'w-full pl-5 pt-1.5 pb-1 border-l-2 border-hospital-accent/40 ml-4'"
            >
              <router-link to="/deliveries" style="--i: 0" @click="openMenus.deliveries = false" class="sub-link flex items-center text-hospital-strong text-xs md:text-sm rounded-lg transition-all hover:bg-hospital-border/30 hover:text-hospital-accent font-medium px-3 py-2.5" :class="isSidebarCollapsed ? 'md:justify-center md:p-2.5 md:w-full' : ''" :title="isSidebarCollapsed ? 'Listar Entregas' : ''" active-class="sub-active">
                <i class="bi bi-boxes text-base mr-2.5" :class="isSidebarCollapsed ? 'md:text-xl md:mr-0' : ''"></i> 
                <span :class="{ 'md:hidden': isSidebarCollapsed }">Listar Entregas</span>
              </router-link>
              <router-link to="/deliveries/register" style="--i: 1" v-if="['Sector Comedor'].includes(userRole)" @click="openMenus.deliveries = false" class="sub-link flex items-center text-hospital-strong text-xs md:text-sm rounded-lg transition-all hover:bg-hospital-border/30 hover:text-hospital-accent font-medium px-3 py-2.5" :class="isSidebarCollapsed ? 'md:justify-center md:p-2.5 md:w-full' : ''" :title="isSidebarCollapsed ? 'Registrar Entregas' : ''" active-class="sub-active">
                <i class="bi bi-person-check text-base mr-2.5" :class="isSidebarCollapsed ? 'md:text-xl md:mr-0' : ''"></i> 
                <span :class="{ 'md:hidden': isSidebarCollapsed }">Registrar Entregas</span>
              </router-link>
              <router-link to="/deliveries/summary" style="--i: 2" @click="openMenus.deliveries = false" class="sub-link flex items-center text-hospital-strong text-xs md:text-sm rounded-lg transition-all hover:bg-hospital-border/30 hover:text-hospital-accent font-medium px-3 py-2.5" :class="isSidebarCollapsed ? 'md:justify-center md:p-2.5 md:w-full' : ''" :title="isSidebarCollapsed ? 'Resumen' : ''" active-class="sub-active">
                <i class="bi bi-bar-chart-line text-base mr-2.5" :class="isSidebarCollapsed ? 'md:text-xl md:mr-0' : ''"></i> 
                <span :class="{ 'md:hidden': isSidebarCollapsed }">Resumen</span>
              </router-link>
            </div>
            </Transition>
          </div>

          <!-- Solicitudes de comida autorizadas-->
          <router-link
            v-if="['Servicio de Alimentación', 'Sector Comedor'].includes(userRole)"
            to="/authorized-meals"
            @click="openMenus.deliveries = false"
            class="nav-link relative flex flex-col md:flex-row items-center justify-center md:px-3 py-2 md:py-3 text-hospital-subtle text-xs md:text-sm rounded-xl no-underline transition-all hover:bg-hospital-border/40 hover:text-hospital-strong shrink-0 min-w-[70px] md:min-w-0"
            :class="isSidebarCollapsed ? 'md:justify-center md:px-2' : 'md:justify-start md:px-4'"
            active-class="nav-active bg-transparent md:bg-hospital-soft text-hospital-accent font-semibold shadow-none md:shadow-sm"
            :title="isSidebarCollapsed ? 'Solicitudes autorizadas' : ''"
          >
            <i class="bi bi-card-checklist text-xl transition-all duration-300" :class="isSidebarCollapsed ? 'md:text-2xl' : 'md:text-xl md:mr-3.5'"></i>
            <span class="nav-label text-[10px] md:text-sm md:font-medium mt-1 md:mt-0 text-center md:text-left leading-tight" :class="{ 'md:hidden': isSidebarCollapsed }">Solicitudes<br class="md:hidden"> autorizadas</span>
          </router-link>

          <!-- Resúmenes / Reportes (Enlace directo dinámico según permisos) -->
          <div v-if="canViewSummariesMenu" class="relative shrink-0 md:w-full">
            <router-link 
              to="/summaries"
              class="nav-link relative flex flex-col md:flex-row items-center justify-center md:px-3 py-2 md:py-3 text-hospital-subtle text-xs md:text-sm rounded-xl transition-all hover:bg-hospital-border/40 hover:text-hospital-strong w-full cursor-pointer min-w-[70px] md:min-w-0"
              :class="isSidebarCollapsed ? 'md:justify-center md:px-2' : 'md:justify-start md:px-4'"
              :title="isSidebarCollapsed ? summariesMenuTitle : ''"
              active-class="nav-active bg-transparent md:bg-hospital-soft text-hospital-accent font-semibold shadow-none md:shadow-sm"
            >
              <span class="flex flex-col md:flex-row items-center w-full" :class="isSidebarCollapsed ? 'md:justify-center' : ''">
                <i class="bi bi-bar-chart-line text-xl transition-all duration-300" :class="[isSidebarCollapsed ? 'md:text-2xl md:mr-0' : 'md:text-xl md:mr-3.5']"></i> 
                <span class="nav-label text-[10px] md:text-sm md:font-medium mt-1 md:mt-0 text-center md:text-left whitespace-pre-line leading-tight" :class="{ 'md:hidden': isSidebarCollapsed }">{{ summariesMenuTitle }}</span>
              </span>
            </router-link>
          </div>

        </nav>
      </div>

      <!-- BOTÓN DE COLAPSAR/ABRIR (SOLO ESCRITORIO) -->
      <div class="hidden md:flex items-center justify-center w-full pt-2 shrink-0 border-t border-hospital-border/40 mt-2">
        <button 
          @click="isSidebarCollapsed = !isSidebarCollapsed"
          class="collapse-btn w-10 h-10 rounded-xl bg-hospital-primary/50 border border-hospital-border text-hospital-muted hover:text-hospital-accent hover:border-hospital-accent/60 hover:bg-hospital-soft/50 flex items-center justify-center transition-all cursor-pointer text-base shadow-sm"
          :title="isSidebarCollapsed ? 'Expandir menú' : 'Colapsar menú'"
        >
          <i class="bi transition-transform duration-300" :class="isSidebarCollapsed ? 'bi-chevron-right' : 'bi-chevron-left'"></i>
        </button>
      </div>
    </aside>

    <!-- SUBMENÚ FLOTANTE PARA CELULAR -->
    <Transition name="submenu">
      <div 
        v-if="openMenus.requests && userRole === 'Jefe de Servicio'" 
        class="md:hidden fixed bottom-24 left-1/2 -translate-x-1/2 w-60 bg-hospital-secondary border border-hospital-border rounded-2xl shadow-2xl p-2.5 z-[999] space-y-1.5"
        ref="requestsMobileRef"
      >
        <router-link 
          to="/requests/new" 
          @click="openMenus.requests = false" 
          class="flex items-center text-hospital-strong text-sm rounded-xl transition-all bg-hospital-primary/60 hover:bg-hospital-border/40 hover:text-hospital-accent font-medium px-4 py-3" 
          :class="route.name === 'request-edit' ? 'sub-active' : ''"
          active-class="sub-active"
        >
          <i class="bi bi-plus-circle text-lg mr-3 text-hospital-accent"></i> 
          <span>Nuevo pedido</span>
        </router-link>
        <router-link 
          to="/requests" 
          @click="openMenus.requests = false" 
          class="flex items-center text-hospital-strong text-sm rounded-xl transition-all bg-hospital-primary/60 hover:bg-hospital-border/40 hover:text-hospital-accent font-medium px-4 py-3" 
          active-class="sub-active"
        >
          <i class="bi bi-cart-check text-lg mr-3 text-hospital-accent"></i> 
          <span>Pedidos del sector</span>
        </router-link>
      </div>
    </Transition>

    <Transition name="submenu">
      <div 
        v-if="openMenus.deliveries && ['Servicio de Alimentación', 'Sector Comedor'].includes(userRole)" 
        class="md:hidden fixed bottom-24 left-1/2 -translate-x-1/2 w-60 bg-hospital-secondary border border-hospital-border rounded-2xl shadow-2xl p-2.5 z-[999] space-y-1.5"
        ref="deliveriesMobileRef"
      >
        <router-link 
          to="/deliveries" 
          @click="openMenus.deliveries = false" 
          class="flex items-center text-hospital-strong text-sm rounded-xl transition-all bg-hospital-primary/60 hover:bg-hospital-border/40 hover:text-hospital-accent font-medium px-4 py-3" 
          active-class="sub-active"
        >
          <i class="bi bi-box-seam text-lg mr-3 text-hospital-accent"></i> 
          <span>Listar Entregas</span>
        </router-link>
        <router-link 
          to="/deliveries/register" 
          v-if="['Sector Comedor'].includes(userRole)"
          @click="openMenus.deliveries = false" 
          class="flex items-center text-hospital-strong text-sm rounded-xl transition-all bg-hospital-primary/60 hover:bg-hospital-border/40 hover:text-hospital-accent font-medium px-4 py-3" 
          active-class="sub-active"
        >
          <i class="bi bi-person-check text-lg mr-3 text-hospital-accent"></i> 
          <span>Registrar Entregas</span>
        </router-link>
        <router-link 
          to="/deliveries/summary" 
          @click="openMenus.deliveries = false" 
          class="flex items-center text-hospital-strong text-sm rounded-xl transition-all bg-hospital-primary/60 hover:bg-hospital-border/40 hover:text-hospital-accent font-medium px-4 py-3" 
          active-class="sub-active"
        >
          <i class="bi bi-bar-chart-line text-lg mr-3 text-hospital-accent"></i> 
          <span>Resumen</span>
        </router-link>
      </div>
    </Transition>

    <!-- CONTENIDO PRINCIPAL Y BARRA SUPERIOR -->
    <div 
      class="flex-1 flex flex-col min-w-0 overflow-hidden relative z-10 transition-all duration-300 md:ml-0"
      :class="isSidebarCollapsed ? 'md:ml-28' : 'md:ml-68'"
    >
      
      <!-- BARRA SUPERIOR (TOPBAR) -->
      <header v-if="!deliveryKioskMode" class="topbar bg-hospital-bar/90 backdrop-blur-md border-b border-hospital-border px-4 md:px-6 py-3 flex justify-between items-center z-30 shrink-0 shadow-sm">
        
        <!-- LOGO ANIMADO MÓVIL -->
        <div class="flex items-center gap-3.5">
          <router-link :to="{ name: 'home' }" class="md:hidden flex items-center justify-center w-12 h-12 rounded-2xl bg-hospital-primary/60 border border-hospital-border p-1.5 shrink-0 shadow-md">
            <Transition name="logo-swap" mode="out-in">
              <img :key="isDarkTheme ? 'dark' : 'light'" :src="hospitalLogo" alt="Logo" class="w-full h-full object-contain" />
            </Transition>
          </router-link>

          <Transition name="title" mode="out-in">
            <h4 :key="pageTitle" class="text-hospital-strong font-semibold text-base md:text-xl m-0 tracking-tight whitespace-pre-line">{{ pageTitle }}</h4>
          </Transition>
        </div>
        
        <!-- Menú de usuario -->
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
      :user-sector-id="userSectorId"
      @close="isProfileModalOpen = false"
    />

    <!-- AVISOS Y CONFIRMACIÓN COMUNES (useAvisos) -->
    <AvisosLista />
    <ConfirmDialog
      :is-open="avisos.confirmacion.abierta"
      :title="avisos.confirmacion.titulo"
      :message="avisos.confirmacion.mensaje"
      :confirm-text="avisos.confirmacion.textoConfirmar"
      :danger="avisos.confirmacion.peligro"
      @confirm="avisos.confirmacion.responder(true)"
      @cancel="avisos.confirmacion.responder(false)"
    />

  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { useRoute } from 'vue-router';
import { useUserMenu } from '../../composables/useUserMenu';
import UserProfileModal from '../common/UserProfileModal.vue';
import AvisosLista from '../common/AvisosLista.vue';
import ConfirmDialog from '../common/ConfirmDialog.vue';
import { useAvisos } from '../../stores/avisosStore';
import { useTheme } from '@/composables/UseTheme';
import logoOscuro from '../../assets/hospital-icon-animado-oscuro.svg';
import logoClaro from '../../assets/hospital-icon-animado-claro.svg';

const route = useRoute();
const avisos = useAvisos();
const deliveryKioskMode = ref(false);
const handleDeliveryKioskModeChange = (event) => {
  deliveryKioskMode.value = Boolean(event.detail?.enabled);
};

window.addEventListener('delivery-kiosk-mode-change', handleDeliveryKioskModeChange);

const {
  isUserDropdownOpen,
  isProfileModalOpen,
  dropdownRef,
  userName,
  userInitial,
  userRole,
  userSector,
  userSectorId,
  openProfileModal,
  handleLogout,
  authStore
} = useUserMenu();

// Visibilidad y título dinámico del enlace de Resúmenes / Reportes según permisos
const canViewSummariesMenu = computed(() =>
  authStore.hasPermission('summary_requests_show') ||
  authStore.hasPermission('summary_autorizations_show') ||
  authStore.hasPermission('summary_deliveries_show')
);

const summariesMenuTitle = computed(() => {
  const req = authStore.hasPermission('summary_requests_show');
  const auth = authStore.hasPermission('summary_autorizations_show');
  const del = authStore.hasPermission('summary_deliveries_show');

  if ((req && del) || auth) return 'Reportes y\nEstadísticas';
  if (req) return 'Resumen pedidos';
  if (del) return 'Resumen de\nentregas';
  return 'Resúmenes';
});

const openMenus = ref({
  requests: false,
  deliveries: false,
  summaries: false,
  settings: false
});

const requestsMenuRef = ref(null);
const deliveriesMenuRef = ref(null);
const requestsMobileRef = ref(null);
const deliveriesMobileRef = ref(null);
const summariesMenuRef = ref(null);
const summariesMobileRef = ref(null);

const handleClickOutside = (event) => {
  if (
    openMenus.value.requests &&
    requestsMenuRef.value && !requestsMenuRef.value.contains(event.target) &&
    requestsMobileRef.value && !requestsMobileRef.value.contains(event.target)
  ) {
    openMenus.value.requests = false;
  }
  if (
    openMenus.value.deliveries &&
    deliveriesMenuRef.value && !deliveriesMenuRef.value.contains(event.target) &&
    deliveriesMobileRef.value && !deliveriesMobileRef.value.contains(event.target)
  ) {
    openMenus.value.deliveries = false;
  }
  if (
    openMenus.value.summaries &&
    summariesMenuRef.value && !summariesMenuRef.value.contains(event.target) &&
    summariesMobileRef.value && !summariesMobileRef.value.contains(event.target)
  ) {
    openMenus.value.summaries = false;
  }
};

onMounted(() => {
  document.addEventListener('click', handleClickOutside);
});

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside);
  window.removeEventListener('delivery-kiosk-mode-change', handleDeliveryKioskModeChange);
});

const isSidebarCollapsed = ref(false);
const { isDarkTheme, toggleTheme } = useTheme();
const hospitalLogo = computed(() => (isDarkTheme.value ? logoOscuro : logoClaro));

const toggleMenu = (menu) => {
  const currentState = openMenus.value[menu];
  openMenus.value.requests = false;
  openMenus.value.deliveries = false;
  openMenus.value.summaries = false;
  openMenus.value[menu] = !currentState;
};

const pageTitle = computed(() =>
  route.name === 'summaries' ? summariesMenuTitle.value : (route.meta.title || 'Panel Principal')
);

const mouseX = ref(0);
const mouseY = ref(0);

const handleMouseMove = (e) => {
  mouseX.value = e.clientX;
  mouseY.value = e.clientY;
};
</script>

<style scoped>
.app-aside {animation: asideIn 0.55s cubic-bezier(0.22, 1, 0.36, 1) backwards;}
.topbar    { animation: topbarIn 0.5s 0.1s cubic-bezier(0.22, 1, 0.36, 1) backwards; }

@keyframes asideIn {
  from { opacity: 0; transform: translateY(100%); }
  to   { opacity: 1; transform: translateY(0); }
}
@keyframes topbarIn {
  from { opacity: 0; transform: translateY(-100%); }
  to   { opacity: 1; transform: translateY(0); }
}
/* --sheen-pos y --scan-pos están registradas con @property en style.css */
@keyframes asideInDesktop {
  from { opacity: 0; transform: translateX(-24px); }
  to   { opacity: 1; transform: translateX(0); }
}
@media (min-width: 768px) {
  .app-aside { animation-name: asideInDesktop; }
}

.dropdown-enter-active .dd-item:nth-of-type(3) { animation-delay: 0.15s; }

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

.nav-link { transition: transform 0.24s cubic-bezier(0.34, 1.56, 0.64, 1), background-color 0.2s ease, color 0.2s ease, box-shadow 0.25s ease; }
.nav-link:active { transform: scale(0.96); }
.nav-link .bi:not(.bi-chevron-down) { transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1), color 0.2s ease; }
.nav-link:hover .bi:not(.bi-chevron-down) { transform: translateX(2px) scale(1.18) rotate(-6deg); }

@media (min-width: 768px) {
  .desktop-nav .nav-link:hover {
    transform: translateX(3px);
  }
  .desktop-nav .nav-link:active {
    transform: translateX(1px) scale(0.97);
  }
  .desktop-nav .nav-link::after {
    content: '';
    position: absolute;
    left: 0;
    top: 24%;
    bottom: 24%;
    width: 3px;
    border-radius: 9999px;
    background: color-mix(in srgb, var(--accent) 55%, transparent);
    transform: scaleY(0);
    transition: transform 0.24s cubic-bezier(0.22, 1, 0.36, 1);
  }
  .desktop-nav .nav-link:hover::after {
    transform: scaleY(0.75);
  }
  .desktop-nav .nav-active:hover::after {
    transform: scaleY(0);
  }
}

.nav-active {
  background: var(--hospital-soft, rgba(0,0,0,0.05));
  color: var(--accent);
  font-weight: 600;
  /* Brillo que cruza el ítem activo */
  background-image: linear-gradient(100deg, transparent 35%, var(--item-sheen) 50%, transparent 65%);
  background-size: 250% 100%;
  background-repeat: no-repeat;
  animation: itemSheen 3.4s ease-in-out infinite;
}
@keyframes itemSheen {
  0%       { background-position: 100% 0; }
  60%, 100% { background-position: 0 0; }
}
@media (min-width: 768px) {
  .nav-active::before {
    content: '';
    position: absolute;
    top: 18%;
    bottom: 18%;
    left: 0;
    width: 3px;
    border-radius: 9999px;
    background: var(--accent);
    box-shadow: 0 0 10px color-mix(in srgb, var(--accent) 55%, transparent);
    animation: barY 0.35s cubic-bezier(0.22, 1, 0.36, 1);
  }
}
@keyframes barY {
  from { transform: scaleY(0); }
  to   { transform: scaleY(1); }
}

.submenu-enter-active { transition: opacity 0.22s ease, transform 0.28s cubic-bezier(0.22, 1, 0.36, 1); }
.submenu-leave-active { transition: opacity 0.15s ease, transform 0.15s ease; }
.submenu-enter-from,
.submenu-leave-to { opacity: 0; transform: translateY(6px); }
@media (min-width: 768px) {
  .submenu-enter-from,
  .submenu-leave-to { transform: translateY(-6px); }
  .submenu-enter-active .sub-link {
    animation: subItemIn 0.28s cubic-bezier(0.22, 1, 0.36, 1) backwards;
    animation-delay: calc(var(--i, 0) * 45ms);
  }
}
@keyframes subItemIn {
  from { opacity: 0; transform: translateX(-8px); }
  to   { opacity: 1; transform: translateX(0); }
}

.sub-link { transition: transform 0.22s cubic-bezier(0.34, 1.56, 0.64, 1), background-color 0.2s ease, color 0.2s ease; }
.sub-link:hover { transform: translateX(3px); }
.sub-link .bi { display: inline-block; transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1); }
.sub-link:hover .bi { transform: translateX(2px) scale(1.2); }

.sub-active {
  position: relative;
  border: 1px solid color-mix(in srgb, var(--accent) 55%, var(--border-color)) !important;
  background: color-mix(in srgb, var(--accent) 16%, var(--bg-secondary)) !important;
  color: var(--accent) !important;
  font-weight: 700;
  box-shadow: inset 0 0 0 1px color-mix(in srgb, var(--accent) 12%, transparent), 0 2px 8px color-mix(in srgb, var(--accent) 12%, transparent);
}
.sub-active::before {
  content: '';
  position: absolute;
  top: 20%;
  bottom: 20%;
  left: 0;
  width: 4px;
  border-radius: 9999px;
  background: var(--accent);
}
.sub-active .bi { color: var(--accent) !important; }

.collapse-btn { transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1), background-color 0.2s ease, border-color 0.2s ease, color 0.2s ease; }
.collapse-btn:hover { transform: scale(1.08); }
.collapse-btn:active { transform: scale(0.92); }

.logo-swap-enter-active { transition: opacity 0.25s ease, transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1); }
.logo-swap-leave-active { transition: opacity 0.12s ease, transform 0.12s ease; }
.logo-swap-enter-from { opacity: 0; transform: scale(0.8) rotate(-6deg); }
.logo-swap-leave-to   { opacity: 0; transform: scale(0.9); }

.title-enter-active { transition: opacity 0.25s ease, transform 0.3s cubic-bezier(0.22, 1, 0.36, 1); }
.title-leave-active { transition: opacity 0.12s ease, transform 0.12s ease; }
.title-enter-from { opacity: 0; transform: translateY(8px); }
.title-leave-to   { opacity: 0; transform: translateY(-8px); }

.user-avatar { transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.3s ease; }
.group:hover .user-avatar { transform: scale(1.08); box-shadow: 0 0 0 3px color-mix(in srgb, var(--accent) 25%, transparent); }
.group:active .user-avatar { transform: scale(0.95); }

.dropdown-menu { transform-origin: top right; }
.dropdown-enter-active { transition: opacity 0.18s ease, transform 0.28s cubic-bezier(0.34, 1.4, 0.64, 1); }
.dropdown-leave-active { transition: opacity 0.12s ease, transform 0.12s ease; }
.dropdown-enter-from,
.dropdown-leave-to { opacity: 0; transform: translateY(-8px) scale(0.95); }
.dd-icon { display: inline-block; transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1); }
.dd-item:hover .dd-icon { transform: scale(1.2) translateX(2px); }

.page-enter-active { transition: opacity 0.25s ease, transform 0.3s cubic-bezier(0.22, 1, 0.36, 1); }
.page-leave-active { transition: opacity 0.12s ease; }
.page-enter-from { opacity: 0; transform: translateY(10px); }
.page-leave-to   { opacity: 0; }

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

@media (prefers-reduced-motion: reduce) {
  .app-aside, .topbar, .logo-box, .logo-caption, nav > *, .nav-active, .nav-active::before,
  .nav-active .bi, .submenu-enter-active .sub-link, .dropdown-enter-active .dd-item { animation: none !important; }
  .nav-link, .sub-link, .collapse-btn, .logo-box, .user-avatar, .dd-icon,
  .submenu-enter-active, .submenu-leave-active, .title-enter-active, .title-leave-active,
  .dropdown-enter-active, .dropdown-leave-active, .page-enter-active, .page-leave-active,
  .logo-swap-enter-active, .logo-swap-leave-active { transition: none; }
}
</style>
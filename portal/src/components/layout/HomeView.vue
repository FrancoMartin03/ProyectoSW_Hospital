<!-- src/views/HomeView.vue -->
<template>
  <div class="p-6 md:p-8 space-y-6 text-[#e2e8f0]">
    
    <!-- TARJETA DE BIENVENIDA -->
    <div class="bg-[#0d3330] border border-[#164e4b] rounded-2xl p-6 shadow-xl relative overflow-hidden border-l-4 border-l-[#3bf4c7]">
      <div class="flex flex-col md:flex-row justify-between items-md-center gap-4">
        <div>
          <span class="inline-block px-3 py-1 bg-[#134642] text-[#3bf4c7] text-xs uppercase tracking-wider font-bold rounded-full mb-3">
            {{ userRole || 'Personal Hospitalario' }}
          </span>
          <h2 class="text-2xl md:text-3xl font-bold text-white mb-2">
            ¡Bienvenido/a, {{ userName }}!
          </h2>
          <p class="text-[#cbd5e1] text-sm md:text-base max-w-2xl m-0">
            Panel de gestión operativa del Servicio de Alimentación del hospital.
          </p>
        </div>
      </div>
    </div>

    <!-- SECCIÓN DE ACCESOS RÁPIDOS -->
    <div>
      <h6 class="text-xs font-bold uppercase tracking-wider text-[#94a3b8] mb-4">
        Accesos y Módulos Operativos
      </h6>

      <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        
        <!-- Módulo de Usuarios (Solo Administrador) -->
        <div class="bg-[#0d3330] border border-[#164e4b] rounded-xl p-5 flex flex-col justify-between shadow-md hover:border-[#3bf4c7]/50 transition-all">
          <div>
            <div class="w-12 h-12 rounded-lg bg-[#134642] text-[#3bf4c7] flex items-center justify-center text-xl mb-4">
              <i class="bi bi-people-fill"></i>
            </div>
            <h5 class="text-white font-bold text-lg mb-1">Usuarios</h5>
            <p class="text-xs text-[#94a3b8] mb-4">Control de accesos, perfiles y roles del personal del hospital.</p>
          </div>
          <router-link to="/users" class="text-xs font-bold text-[#3bf4c7] hover:underline flex items-center gap-1.5 no-underline">
            Administrar personal <i class="bi bi-arrow-right"></i>
          </router-link>
        </div>

        <!-- Módulo de Sectores -->
        <div class="bg-[#0d3330] border border-[#164e4b] rounded-xl p-5 flex flex-col justify-between shadow-md hover:border-[#3bf4c7]/50 transition-all">
          <div>
            <div class="w-12 h-12 rounded-lg bg-[#134642] text-[#3bf4c7] flex items-center justify-center text-xl mb-4">
              <i class="bi bi-building-fill"></i>
            </div>
            <h5 class="text-white font-bold text-lg mb-1">Sectores</h5>
            <p class="text-xs text-[#94a3b8] mb-4">Gestión de servicios médicos, salas y áreas de internación.</p>
          </div>
          <router-link to="/sectors" class="text-xs font-bold text-[#3bf4c7] hover:underline flex items-center gap-1.5 no-underline">
            Ver sectores <i class="bi bi-arrow-right"></i>
          </router-link>
        </div>

        <!-- Módulo de Autorizaciones -->
        <div class="bg-[#0d3330] border border-[#164e4b] rounded-xl p-5 flex flex-col justify-between shadow-md hover:border-[#3bf4c7]/50 transition-all">
          <div>
            <div class="w-12 h-12 rounded-lg bg-[#134642] text-[#3bf4c7] flex items-center justify-center text-xl mb-4">
              <i class="bi bi-check2-square"></i>
            </div>
            <h5 class="text-white font-bold text-lg mb-1">Autorizaciones</h5>
            <p class="text-xs text-[#94a3b8] mb-4">Validación y seguimiento de solicitudes de raciones especiales.</p>
          </div>
          <router-link to="/authorizations" class="text-xs font-bold text-[#3bf4c7] hover:underline flex items-center gap-1.5 no-underline">
            Revisar solicitudes <i class="bi bi-arrow-right"></i>
          </router-link>
        </div>

        <!-- Módulo de Cupos -->
        <div class="bg-[#0d3330] border border-[#164e4b] rounded-xl p-5 flex flex-col justify-between shadow-md hover:border-[#3bf4c7]/50 transition-all">
          <div>
            <div class="w-12 h-12 rounded-lg bg-[#134642] text-[#3bf4c7] flex items-center justify-center text-xl mb-4">
              <i class="bi bi-speedometer2"></i>
            </div>
            <h5 class="text-white font-bold text-lg mb-1">Cupos</h5>
            <p class="text-xs text-[#94a3b8] mb-4">Asignación y control de cupos diarios por sector o servicio.</p>
          </div>
          <router-link to="/quotas" class="text-xs font-bold text-[#3bf4c7] hover:underline flex items-center gap-1.5 no-underline">
            Gestionar cupos <i class="bi bi-arrow-right"></i>
          </router-link>
        </div>

      </div>
    </div>

  </div>
</template>

<script setup>
import { computed } from 'vue';
import { useAuthStore } from '../../stores/authStore';

const authStore = useAuthStore();

const userName = computed(() => authStore.user?.nombre || authStore.user?.nombre_completo || 'Usuario');
const userRole = computed(() => authStore.userRole || 'Personal Hospitalario');
</script>
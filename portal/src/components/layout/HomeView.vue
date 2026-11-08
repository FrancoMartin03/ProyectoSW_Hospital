<!-- src/views/HomeView.vue -->
<template>
  <div 
    @mousemove="handleMouseMove"
    class="p-4 sm:p-6 md:p-8 space-y-6 text-hospital-text min-h-full relative overflow-hidden"
  >
    
    <!-- FONDO INTERACTIVO -->
    <div class="absolute inset-0 app-grid pointer-events-none"></div>

    <!-- Spotlight interactivo que sigue al mouse -->
    <div 
      class="pointer-events-none fixed inset-0 transition-opacity duration-300 z-0"
      :style="{
        background: `radial-gradient(600px circle at ${mouseX}px ${mouseY}px, var(--spotlight), transparent 40%)`
      }"
    ></div>

    <!-- Orbes flotantes animados de fondo -->
    <div class="absolute top-10 left-10 w-72 h-72 bg-hospital-accent/10 rounded-full blur-[100px] pointer-events-none animate-float-slow z-0"></div>
    <div class="absolute bottom-10 right-10 w-96 h-96 bg-hospital-border/40 rounded-full blur-[120px] pointer-events-none animate-float-reverse z-0"></div>

    <!-- CONTENIDO PRINCIPAL -->
    <div class="relative z-10 space-y-6">

      <!-- TARJETA DE BIENVENIDA -->
      <div class="welcome-card bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-2xl p-6 shadow-xl relative overflow-hidden border-l-4 border-l-hospital-accent">
        <div class="welcome-glow" aria-hidden="true"></div>
        <div class="relative flex flex-col md:flex-row justify-between items-md-center gap-4">
          <div>
            <span class="welcome-badge inline-block px-3 py-1 bg-hospital-soft text-hospital-accent text-xs uppercase tracking-wider font-bold rounded-full mb-3">
              {{ userRole || 'Personal Hospitalario' }}
            </span>
            <h2 class="welcome-title text-2xl md:text-3xl font-bold text-hospital-strong mb-2">
              ¡Bienvenido/a, {{ userName }}!
            </h2>
            <p class="welcome-text text-hospital-subtle text-sm md:text-base max-w-2xl m-0">
              Panel de control centralizado para la administración del Servicio de Alimentación del hospital.
            </p>
          </div>
        </div>
      </div>

      <!-- SECCIÓN DE ACCESOS RÁPIDOS ( SEGÚN ROL) -->
      <div>
        <h6 class="section-title text-xs font-bold uppercase tracking-wider text-hospital-muted mb-4">
          Accesos y Módulos Operativos
        </h6>

        <div class="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">

          <!-- Módulo de Autorizaciones (Servicio de Alimentación) -->
          <div v-if="['Servicio de Alimentación'].includes(userRole)" class="module-card relative bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-xl p-5 flex flex-col justify-between shadow-md hover:border-hospital-accent/50 transition-all">
            <div>
              <div class="module-icon w-12 h-12 rounded-lg bg-hospital-soft text-hospital-accent flex items-center justify-center text-xl mb-4">
                <i class="bi bi-check2-square"></i>
              </div>
              <h5 class="text-hospital-strong font-bold text-lg mb-1">Autorizaciones</h5>
              <p class="text-xs text-hospital-muted mb-4">Validación y seguimiento de solicitudes de raciones especiales.</p>
            </div>
            <router-link to="/authorizations" class="module-link text-xs font-bold text-hospital-accent hover:underline flex items-center gap-1.5 no-underline">
              Revisar solicitudes <i class="bi bi-arrow-right"></i>
            </router-link>
          </div>

          <!-- Módulo de Solicitudes (Servicio de Alimentación, Sector Comedor) -->
          <div v-if="['Servicio de Alimentación', 'Sector Comedor'].includes(userRole)" class="module-card relative bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-xl p-5 flex flex-col justify-between shadow-md hover:border-hospital-accent/50 transition-all">
            <div>
              <div class="module-icon w-12 h-12 rounded-lg bg-hospital-soft text-hospital-accent flex items-center justify-center text-xl mb-4">
                <i class="bi bi-bag-check"></i>
              </div>
              <h5 class="text-hospital-strong font-bold text-lg mb-1">Solicitudes</h5>
              <p class="text-xs text-hospital-muted mb-4">Control y seguimiento de solicitudes autorizadas en el sistema.</p>
            </div>
            <router-link to="/meals" class="module-link text-xs font-bold text-hospital-accent hover:underline flex items-center gap-1.5 no-underline">
              Ver solicitudes <i class="bi bi-arrow-right"></i>
            </router-link>
          </div>

          <!-- Módulo de Sectores / Servicios (Servicio de Alimentación, Sector Comedor) -->
          <div v-if="['Servicio de Alimentación', 'Sector Comedor'].includes(userRole)" class="module-card relative bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-xl p-5 flex flex-col justify-between shadow-md hover:border-hospital-accent/50 transition-all">
            <div>
              <div class="module-icon w-12 h-12 rounded-lg bg-hospital-soft text-hospital-accent flex items-center justify-center text-xl mb-4">
                <i class="bi bi-building-fill"></i>
              </div>
              <h5 class="text-hospital-strong font-bold text-lg mb-1">Sectores</h5>
              <p class="text-xs text-hospital-muted mb-4">Gestión de servicios médicos, salas y áreas de internación.</p>
            </div>
            <router-link to="/sectors" class="module-link text-xs font-bold text-hospital-accent hover:underline flex items-center gap-1.5 no-underline">
              Ver sectores <i class="bi bi-arrow-right"></i>
            </router-link>
          </div>

          <!-- Módulo de Cupos (Servicio de Alimentación, Jefe de Servicio) -->
          <div v-if="['Servicio de Alimentación', 'Jefe de Servicio'].includes(userRole)" class="module-card relative bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-xl p-5 flex flex-col justify-between shadow-md hover:border-hospital-accent/50 transition-all">
            <div>
              <div class="module-icon w-12 h-12 rounded-lg bg-hospital-soft text-hospital-accent flex items-center justify-center text-xl mb-4">
                <i class="bi bi-speedometer2"></i>
              </div>
              <h5 class="text-hospital-strong font-bold text-lg mb-1">Cupos</h5>
              <p class="text-xs text-hospital-muted mb-4">Asignación y control de cupos diarios por sector o servicio.</p>
            </div>
            <router-link to="/quotas" class="module-link text-xs font-bold text-hospital-accent hover:underline flex items-center gap-1.5 no-underline">
              Gestionar cupos <i class="bi bi-arrow-right"></i>
            </router-link>
          </div>

          <!-- Módulo de Personal (Servicio de Alimentación, Jefe de Servicio) -->
          <div v-if="['Servicio de Alimentación', 'Jefe de Servicio'].includes(userRole)" class="module-card relative bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-xl p-5 flex flex-col justify-between shadow-md hover:border-hospital-accent/50 transition-all">
            <div>
              <div class="module-icon w-12 h-12 rounded-lg bg-hospital-soft text-hospital-accent flex items-center justify-center text-xl mb-4">
                <i class="bi bi-person-badge"></i>
              </div>
              <h5 class="text-hospital-strong font-bold text-lg mb-1">Personal</h5>
              <p class="text-xs text-hospital-muted mb-4">Administración y registros del personal del hospital.</p>
            </div>
            <router-link to="/personnel" class="module-link text-xs font-bold text-hospital-accent hover:underline flex items-center gap-1.5 no-underline">
              Ver personal <i class="bi bi-arrow-right"></i>
            </router-link>
          </div>

          <!-- Módulo: Nuevo Pedido (Jefe de Servicio) -->
          <div v-if="['Jefe de Servicio'].includes(userRole)" class="module-card relative bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-xl p-5 flex flex-col justify-between shadow-md hover:border-hospital-accent/50 transition-all">
            <div>
              <div class="module-icon w-12 h-12 rounded-lg bg-hospital-soft text-hospital-accent flex items-center justify-center text-xl mb-4">
                <i class="bi bi-plus-circle"></i>
              </div>
              <h5 class="text-hospital-strong font-bold text-lg mb-1">Nuevo pedido</h5>
              <p class="text-xs text-hospital-muted mb-4">Creación de nuevas solicitudes y pedidos de raciones.</p>
            </div>
            <router-link to="/requests/new" class="module-link text-xs font-bold text-hospital-accent hover:underline flex items-center gap-1.5 no-underline">
              Crear pedido <i class="bi bi-arrow-right"></i>
            </router-link>
          </div>

          <!-- Módulo: Mis Pedidos (Jefe de Servicio) -->
          <div v-if="['Jefe de Servicio'].includes(userRole)" class="module-card relative bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-xl p-5 flex flex-col justify-between shadow-md hover:border-hospital-accent/50 transition-all">
            <div>
              <div class="module-icon w-12 h-12 rounded-lg bg-hospital-soft text-hospital-accent flex items-center justify-center text-xl mb-4">
                <i class="bi bi-cart-check"></i>
              </div>
              <h5 class="text-hospital-strong font-bold text-lg mb-1">Mis pedidos</h5>
              <p class="text-xs text-hospital-muted mb-4">Seguimiento y estado histórico de pedidos realizados.</p>
            </div>
            <router-link to="/requests" class="module-link text-xs font-bold text-hospital-accent hover:underline flex items-center gap-1.5 no-underline">
              Ver pedidos <i class="bi bi-arrow-right"></i>
            </router-link>
          </div>

          <!-- Módulo de Entregas (Servicio de Alimentación, Sector Comedor) -->
          <div v-if="['Servicio de Alimentación', 'Sector Comedor'].includes(userRole)" class="module-card relative bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-xl p-5 flex flex-col justify-between shadow-md hover:border-hospital-accent/50 transition-all">
            <div>
              <div class="module-icon w-12 h-12 rounded-lg bg-hospital-soft text-hospital-accent flex items-center justify-center text-xl mb-4">
                <i class="bi bi-box-seam"></i>
              </div>
              <h5 class="text-hospital-strong font-bold text-lg mb-1">Entregas</h5>
              <p class="text-xs text-hospital-muted mb-4">Control, registro y listado de entregas de raciones.</p>
            </div>
            <router-link to="/deliveries" class="module-link text-xs font-bold text-hospital-accent hover:underline flex items-center gap-1.5 no-underline">
              Gestionar entregas <i class="bi bi-arrow-right"></i>
            </router-link>
          </div>

          <!-- Módulo de Menús (Servicio de Alimentación, Jefe de Servicio) -->
          <div v-if="['Servicio de Alimentación', 'Jefe de Servicio'].includes(userRole)" class="module-card relative bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-xl p-5 flex flex-col justify-between shadow-md hover:border-hospital-accent/50 transition-all">
            <div>
              <div class="module-icon w-12 h-12 rounded-lg bg-hospital-soft text-hospital-accent flex items-center justify-center text-xl mb-4">
                <i class="bi bi-journal-text"></i>
              </div>
              <h5 class="text-hospital-strong font-bold text-lg mb-1">Menús</h5>
              <p class="text-xs text-hospital-muted mb-4">Configuración y visualización de planes de menú hospitalarios.</p>
            </div>
            <router-link to="/menus" class="module-link text-xs font-bold text-hospital-accent hover:underline flex items-center gap-1.5 no-underline">
              Ver menús <i class="bi bi-arrow-right"></i>
            </router-link>
          </div>

          <!-- Módulo de Resúmenes (Disponible para todos) -->
          <div class="module-card relative bg-hospital-secondary/90 backdrop-blur-md border border-hospital-border rounded-xl p-5 flex flex-col justify-between shadow-md hover:border-hospital-accent/50 transition-all">
            <div>
              <div class="module-icon w-12 h-12 rounded-lg bg-hospital-soft text-hospital-accent flex items-center justify-center text-xl mb-4">
                <i class="bi bi-clipboard-check"></i>
              </div>
              <h5 class="text-hospital-strong font-bold text-lg mb-1">Resúmenes</h5>
              <p class="text-xs text-hospital-muted mb-4">Reportes estadísticos y resúmenes generales de operaciones.</p>
            </div>
            <router-link to="/summary" class="module-link text-xs font-bold text-hospital-accent hover:underline flex items-center gap-1.5 no-underline">
              Ver resúmenes <i class="bi bi-arrow-right"></i>
            </router-link>
          </div>

        </div>
      </div>

    </div>

  </div>
</template>

<script setup>
import { ref, computed } from 'vue';
import { useAuthStore } from '../../stores/authStore';

const authStore = useAuthStore();

const userName = computed(() => authStore.user?.nombre || authStore.user?.nombre_completo || 'Usuario');
const userRole = computed(() => authStore.userRole || 'Personal Hospitalario');

// Coordenadas del mouse para el efecto spotlight interactivo
const mouseX = ref(0);
const mouseY = ref(0);

const handleMouseMove = (e) => {
  mouseX.value = e.clientX;
  mouseY.value = e.clientY;
};
</script>

<style scoped>

/* ---------- Tarjeta de bienvenida ---------- */
.welcome-card { animation: cardRise 0.65s cubic-bezier(0.22, 1, 0.36, 1) backwards; }
.welcome-badge { animation: badgePop 0.6s 0.2s cubic-bezier(0.34, 1.56, 0.64, 1) backwards; }
.welcome-title { animation: textRise 0.6s 0.3s cubic-bezier(0.22, 1, 0.36, 1) backwards; }
.welcome-text  { animation: textRise 0.6s 0.42s cubic-bezier(0.22, 1, 0.36, 1) backwards; }

/* Brillo suave que cruza la tarjeta una sola vez */
.welcome-card::after {
  content: '';
  position: absolute;
  inset: 0;
  background: linear-gradient(110deg, transparent 35%, color-mix(in srgb, var(--accent) 10%, transparent) 50%, transparent 65%);
  transform: translateX(-120%);
  animation: sheen 1.4s 0.7s ease-out forwards;
  pointer-events: none;
}

/* Resplandor decorativo  */
.welcome-glow {
  position: absolute;
  right: -60px;
  top: -80px;
  width: 260px;
  height: 260px;
  border-radius: 9999px;
  background: radial-gradient(circle, color-mix(in srgb, var(--accent) 16%, transparent), transparent 70%);
  pointer-events: none;
  animation: glowBreath 5s ease-in-out infinite;
}

@keyframes cardRise {
  from { opacity: 0; transform: translateY(20px) scale(0.985); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}
@keyframes badgePop {
  from { opacity: 0; transform: scale(0.6); }
  to   { opacity: 1; transform: scale(1); }
}
@keyframes textRise {
  from { opacity: 0; transform: translateY(12px); }
  to   { opacity: 1; transform: translateY(0); }
}
@keyframes sheen {
  to { transform: translateX(120%); }
}
@keyframes glowBreath {
  0%, 100% { opacity: 0.6; transform: scale(1); }
  50%      { opacity: 1; transform: scale(1.15); }
}

/* ---------- Título de sección ---------- */
.section-title { animation: textRise 0.5s 0.5s cubic-bezier(0.22, 1, 0.36, 1) backwards; }

/* ---------- Tarjetas de módulos ---------- */
.module-card {
  animation: moduleIn 0.6s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  transition: transform 0.3s cubic-bezier(0.22, 1, 0.36, 1), box-shadow 0.3s ease, border-color 0.2s ease;
}
.module-card:nth-child(1) { animation-delay: 0.55s; }
.module-card:nth-child(2) { animation-delay: 0.61s; }
.module-card:nth-child(3) { animation-delay: 0.67s; }
.module-card:nth-child(4) { animation-delay: 0.73s; }
.module-card:nth-child(n+5) { animation-delay: 0.79s; }

.module-card:hover {
  transform: translateY(-5px);
  box-shadow: var(--shadow-card-hover);
}
.module-card:active { transform: translateY(-2px) scale(0.99); }

@keyframes moduleIn {
  from { opacity: 0; transform: translateY(24px) scale(0.96); }
  to   { opacity: 1; transform: translateY(0) scale(1); }
}

/* Ícono del módulo */
.module-icon { transition: transform 0.35s cubic-bezier(0.34, 1.56, 0.64, 1), background-color 0.25s ease, color 0.25s ease; }
.module-card:hover .module-icon {
  transform: scale(1.12) rotate(-6deg);
  background-color: var(--accent);
  color: var(--accent-contrast);
}

.module-link::after { content: ''; position: absolute; inset: 0; border-radius: 0.75rem; }
.module-link .bi { display: inline-block; transition: transform 0.3s cubic-bezier(0.34, 1.56, 0.64, 1); }
.module-card:hover .module-link .bi { transform: translateX(5px); }
.module-link:focus-visible { outline: none; }
.module-card:has(.module-link:focus-visible) { box-shadow: 0 0 0 2px var(--accent); }

/* ---------- Animaciones del fondo interactivo ---------- */
@keyframes floatSlow {
  0%, 100% {
    transform: translate(0, 0) scale(1);
  }
  50% {
    transform: translate(40px, -30px) scale(1.1);
  }
}

@keyframes floatReverse {
  0%, 100% {
    transform: translate(0, 0) scale(1);
  }
  50% {
    transform: translate(-45px, 35px) scale(1.06);
  }
}

.animate-float-slow {
  animation: floatSlow 10s ease-in-out infinite;
}

.animate-float-reverse {
  animation: floatReverse 12s ease-in-out infinite;
}

/* ---------- Accesibilidad ---------- */
@media (prefers-reduced-motion: reduce) {
  .welcome-card, .welcome-badge, .welcome-title, .welcome-text, .section-title,
  .welcome-glow, .module-card { animation: none; }
  .welcome-card::after { display: none; }
  .module-card, .module-icon, .module-link .bi { transition: none; }
  .module-card:hover, .module-card:active { transform: none; }
}
</style>
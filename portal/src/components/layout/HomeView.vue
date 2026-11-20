<!-- src/views/HomeView.vue -->
<template>
  <main class="relative isolate min-h-full overflow-hidden p-4 sm:p-6 xl:p-8 text-hospital-text" @mousemove="handleMouseMove">
    <div class="absolute inset-0 app-grid pointer-events-none opacity-60" aria-hidden="true"></div>
    <div
      class="pointer-events-none fixed inset-0 z-0 transition-opacity duration-300"
      :style="{ background: `radial-gradient(560px circle at ${mouseX}px ${mouseY}px, var(--spotlight), transparent 42%)` }"
      aria-hidden="true"
    ></div>

    <!-- Orbes ambientales -->
    <div class="ambient-orb -top-32 right-[4%] w-88 h-88 bg-hospital-accent/15" aria-hidden="true"></div>
    <div class="ambient-orb bottom-8 -left-48 w-100 h-100 bg-hospital-accent/10" aria-hidden="true"></div>

    <div class="relative z-10 mx-auto max-w-[1500px] space-y-8 lg:space-y-10">

      <!-- BIENVENIDA -->
      <header class="welcome anim-rise relative flex items-center justify-between min-h-[265px] overflow-hidden p-6 sm:p-10 xl:p-12 border border-hospital-border rounded-[1.75rem] bg-hospital-secondary" style="--d: 0ms">
        <div class="relative z-10 max-w-[760px]">
          <div class="flex flex-wrap items-center gap-2.5">
            <span class="inline-flex items-center gap-2 min-h-[29px] px-3 py-1 rounded-full text-[0.68rem] font-extrabold uppercase tracking-wider text-hospital-accent bg-hospital-accent/10">
              <span class="w-1.5 h-1.5 rounded-full bg-hospital-accent shadow-[0_0_0_4px_color-mix(in_srgb,var(--accent)_13%,transparent)]"></span>
              Panel de gestión
            </span>
            <span class="inline-flex items-center gap-2 min-h-[29px] px-3 py-1 rounded-full text-[0.68rem] font-extrabold uppercase tracking-wide text-hospital-subtle bg-hospital-primary border border-hospital-border">
              <i class="bi bi-shield-check"></i> {{ userRole }}
            </span>
          </div>

          <h1 class="mt-4 mb-2 text-hospital-strong text-4xl sm:text-5xl xl:text-[3.8rem] leading-[1.05] font-extrabold tracking-tight">
            Hola, <span class="text-hospital-accent">{{ firstName }}</span>.
          </h1>

          <p class="max-w-[620px] m-0 text-hospital-subtle text-sm sm:text-base leading-relaxed">
            Este es tu espacio de trabajo. Desde acá podés acceder a las herramientas de gestión del Servicio de Alimentación habilitadas para tu rol.
          </p>

          <div class="flex flex-wrap items-center gap-3.5 mt-6 text-hospital-muted text-xs font-semibold">
            <span class="inline-flex items-center gap-1.5"><i class="bi bi-calendar3 text-hospital-accent text-sm"></i> Gestión hospitalaria</span>
          </div>
        </div>

        <!-- Elemento visual decorativo del corazón -->
        <div class="hidden md:grid relative place-items-center w-[245px] h-[210px] shrink-0 mx-[3%] ml-4" aria-hidden="true">
          <div class="absolute w-[190px] h-[190px] rounded-full border border-dashed border-hospital-accent/30 heart-ring"></div>
          <div class="absolute w-[145px] h-[145px] rounded-full border border-hospital-accent/30 bg-hospital-accent/5 shadow-[0_0_55px_color-mix(in_srgb,var(--accent)_12%,transparent)]"></div>
          <div class="heart-tile relative z-10 grid place-items-center w-[86px] h-[86px] rounded-[27px] text-hospital-on-accent bg-hospital-accent text-4xl -rotate-7 shadow-[0_14px_35px_color-mix(in_srgb,var(--accent)_28%,transparent)]">
            <i class="bi bi-heart-pulse-fill"></i>
          </div>
          <div class="heart-orbit absolute z-20 w-[190px] h-[190px]">
            <span class="orbit-sat orbit-sat--a grid place-items-center w-[34px] h-[34px] rounded-xl border border-hospital-border text-hospital-accent bg-hospital-primary shadow-md">
              <i class="bi bi-plus-lg"></i>
            </span>
            <span class="orbit-sat orbit-sat--b grid place-items-center w-[34px] h-[34px] rounded-xl border border-hospital-border text-hospital-accent bg-hospital-primary shadow-md">
              <i class="bi bi-check-lg"></i>
            </span>
          </div>
        </div>
      </header>

      <!-- DIRECTORIO DE MÓDULOS -->
      <section class="anim-rise min-w-0" style="--d: 120ms">
        <div class="flex items-end justify-between gap-4 mb-5">
          <div>
            <span class="block mb-1 text-hospital-accent text-[0.66rem] font-extrabold tracking-widest uppercase">Accesos directos</span>
            <h2 class="m-0 text-hospital-strong text-xl sm:text-2xl font-extrabold tracking-tight">Módulos y operaciones</h2>
          </div>
          <div class="hidden md:inline-flex items-center gap-2 pb-1 text-hospital-muted text-xs font-semibold"></div>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-[repeat(auto-fill,minmax(280px,1fr))] gap-5">
          
          <!-- 1. Autorizaciones (Solo Servicio de Alimentación)-->
          <router-link v-if="['Servicio de Alimentación'].includes(userRole)" to="/authorizations" class="module-card group">
            <div class="card-glow"></div>
            <div class="flex items-center justify-between mb-4">
              <span class="module-symbol"><i class="bi bi-check2-square"></i></span>
              <span class="text-hospital-muted font-mono text-xs font-bold opacity-60">01</span>
            </div>
            <div class="grid gap-1.5 mb-5">
              <strong class="text-hospital-strong text-base font-extrabold">Autorizaciones</strong>
              <small class="text-hospital-muted text-xs leading-relaxed">Validación y seguimiento de solicitudes de raciones especiales.</small>
            </div>
            <div class="module-action"><span>Revisar solicitudes</span><i class="bi bi-arrow-right"></i></div>
          </router-link>

          <!-- 2. Almuerzos de Residentes (Solo Servicio de Alimentación) -->
          <router-link v-if="['Servicio de Alimentación'].includes(userRole)" to="/resident-lunches" class="module-card group">
            <div class="card-glow"></div>
            <div class="flex items-center justify-between mb-4">
              <span class="module-symbol"><i class="bi bi-calendar-plus"></i></span>
              <span class="text-hospital-muted font-mono text-xs font-bold opacity-60">02</span>
            </div>
            <div class="grid gap-1.5 mb-5">
              <strong class="text-hospital-strong text-base font-extrabold">Residentes</strong>
              <small class="text-hospital-muted text-xs leading-relaxed">Generación de almuerzos autorizados para residentes activos.</small>
            </div>
            <div class="module-action"><span>Gestionar residentes</span><i class="bi bi-arrow-right"></i></div>
          </router-link>

          <!-- 3. Sectores (Servicio de Alimentación y Sector Comedor)-->
          <router-link v-if="['Servicio de Alimentación', 'Sector Comedor'].includes(userRole)" to="/sectors" class="module-card group">
            <div class="card-glow"></div>
            <div class="flex items-center justify-between mb-4">
              <span class="module-symbol"><i class="bi bi-building"></i></span>
              <span class="text-hospital-muted font-mono text-xs font-bold opacity-60">03</span>
            </div>
            <div class="grid gap-1.5 mb-5">
              <strong class="text-hospital-strong text-base font-extrabold">Sectores</strong>
              <small class="text-hospital-muted text-xs leading-relaxed">Gestión de servicios médicos, salas y áreas de internación.</small>
            </div>
            <div class="module-action"><span>Ver sectores</span><i class="bi bi-arrow-right"></i></div>
          </router-link>

          <!-- 4. Cupos (Servicio de Alimentación, Jefe de Servicio y Sector Comedor) -->
          <router-link v-if="['Servicio de Alimentación', 'Jefe de Servicio', 'Sector Comedor'].includes(userRole)" to="/quotas" class="module-card group">
            <div class="card-glow"></div>
            <div class="flex items-center justify-between mb-4">
              <span class="module-symbol"><i class="bi bi-speedometer2"></i></span>
              <span class="text-hospital-muted font-mono text-xs font-bold opacity-60">04</span>
            </div>
            <div class="grid gap-1.5 mb-5">
              <strong class="text-hospital-strong text-base font-extrabold">Cupos</strong>
              <small class="text-hospital-muted text-xs leading-relaxed">Asignación y control de cupos diarios por sector o servicio.</small>
            </div>
            <div class="module-action"><span>Gestionar cupos</span><i class="bi bi-arrow-right"></i></div>
          </router-link>

          <!-- 5. Personal (Servicio de Alimentación y Jefe de Servicio) -->
          <router-link v-if="['Servicio de Alimentación', 'Jefe de Servicio'].includes(userRole)" to="/personnel" class="module-card group">
            <div class="card-glow"></div>
            <div class="flex items-center justify-between mb-4">
              <span class="module-symbol"><i class="bi bi-person-badge"></i></span>
              <span class="text-hospital-muted font-mono text-xs font-bold opacity-60">05</span>
            </div>
            <div class="grid gap-1.5 mb-5">
              <strong class="text-hospital-strong text-base font-extrabold">Personal</strong>
              <small class="text-hospital-muted text-xs leading-relaxed">Administración y registros del personal del hospital.</small>
            </div>
            <div class="module-action"><span>Ver personal</span><i class="bi bi-arrow-right"></i></div>
          </router-link>

          <!-- 6. Nuevo pedido (Jefe de Servicio) -->
          <router-link v-if="['Jefe de Servicio'].includes(userRole)" to="/requests/new" class="module-card module-card--featured group">
            <div class="card-glow"></div>
            <div class="flex items-center justify-between mb-4">
              <span class="module-symbol"><i class="bi bi-plus-circle"></i></span>
              <span class="text-hospital-muted font-mono text-xs font-bold opacity-60">06</span>
            </div>
            <div class="grid gap-1.5 mb-5">
              <strong class="text-hospital-strong text-base font-extrabold">Nuevo pedido</strong>
              <small class="text-hospital-muted text-xs leading-relaxed">Creación de nuevas solicitudes y pedidos de raciones.</small>
            </div>
            <div class="module-action"><span>Crear pedido</span><i class="bi bi-arrow-right"></i></div>
          </router-link>

          <!-- 7. Pedidos del sector (Jefe de Servicio) -->
          <router-link v-if="['Jefe de Servicio'].includes(userRole)" to="/requests" class="module-card group">
            <div class="card-glow"></div>
            <div class="flex items-center justify-between mb-4">
              <span class="module-symbol"><i class="bi bi-cart-check"></i></span>
              <span class="text-hospital-muted font-mono text-xs font-bold opacity-60">07</span>
            </div>
            <div class="grid gap-1.5 mb-5">
              <strong class="text-hospital-strong text-base font-extrabold">Pedidos del sector</strong>
              <small class="text-hospital-muted text-xs leading-relaxed">Seguimiento y estado histórico de pedidos realizados.</small>
            </div>
            <div class="module-action"><span>Ver pedidos</span><i class="bi bi-arrow-right"></i></div>
          </router-link>

          <!-- 8. Entregas (Servicio de Alimentación y Sector Comedor) -->
          <router-link v-if="['Servicio de Alimentación', 'Sector Comedor'].includes(userRole)" to="/deliveries" class="module-card group">
            <div class="card-glow"></div>
            <div class="flex items-center justify-between mb-4">
              <span class="module-symbol"><i class="bi bi-box-seam"></i></span>
              <span class="text-hospital-muted font-mono text-xs font-bold opacity-60">08</span>
            </div>
            <div class="grid gap-1.5 mb-5">
              <strong class="text-hospital-strong text-base font-extrabold">Entregas</strong>
              <small class="text-hospital-muted text-xs leading-relaxed">Control, registro y listado de entregas de raciones.</small>
            </div>
            <div class="module-action"><span>Gestionar entregas</span><i class="bi bi-arrow-right"></i></div>
          </router-link>

          <!-- Resúmenes / Reportes (Dinámico según permisos) -->
          <router-link v-if="summaryCard.visible" to="/summaries" class="module-card group">
            <div class="card-glow"></div>
            <div class="flex items-center justify-between mb-4">
              <span class="module-symbol"><i class="bi bi-bar-chart-line"></i></span>
              <span class="text-hospital-muted font-mono text-xs font-bold opacity-60">10</span>
            </div>
            <div class="grid gap-1.5 mb-5">
              <strong class="text-hospital-strong text-base font-extrabold">{{ summaryCard.title }}</strong>
              <small class="text-hospital-muted text-xs leading-relaxed">{{ summaryCard.description }}</small>
            </div>
            <div class="module-action"><span>{{ summaryCard.action }}</span><i class="bi bi-arrow-right"></i></div>
          </router-link>

        </div>
      </section>
    </div>
  </main>
</template>

<script setup>
import { ref, computed } from 'vue';
import { useAuthStore } from '../../stores/authStore';

const authStore = useAuthStore();
const userName = computed(() => authStore.user?.nombreCompleto || 'Usuario');
const firstName = computed(() => userName.value.trim().split(/\s+/)[0] || 'Usuario');
const userRole = computed(() => authStore.userRole || 'Personal Hospitalario');
const userEmail = computed(() => authStore.user?.email || '');

const summaryCard = computed(() => {
  const req = authStore.hasPermission('summary_requests_show');
  const auth = authStore.hasPermission('summary_autorizations_show');
  const del = authStore.hasPermission('summary_deliveries_show');

  if ((req && del) || auth) {
    return {
      visible: true,
      title: 'Reportes y Estadísticas',
      description: 'Reportes estadísticos y métricas analíticas globales de operaciones.',
      action: 'Ver reportes'
    };
  }
  if (req) {
    return {
      visible: true,
      title: 'Resumen pedidos',
      description: 'Métricas y resumen de solicitudes de raciones de su sector.',
      action: 'Ver resumen'
    };
  }
  if (del) {
    return {
      visible: true,
      title: 'Resumen de entregas',
      description: 'Control estadístico y resumen de entregas realizadas.',
      action: 'Ver resumen'
    };
  }
  return { visible: false };
});

const mouseX = ref(0);
const mouseY = ref(0);
const handleMouseMove = (e) => {
  if (e.pointerType === 'touch') return;
  mouseX.value = e.clientX;
  mouseY.value = e.clientY;
};
</script>

<style scoped>
.ambient-orb { position: absolute; z-index: 0; pointer-events: none; border-radius: 9999px; filter: blur(90px); opacity: .45; }
.welcome { box-shadow: var(--shadow-strong); }
.welcome::before { content: ''; position: absolute; inset: 0 auto 0 0; width: 4px; background: var(--accent); }

.module-card {
  position: relative; display: flex; flex-direction: column; justify-content: space-between; min-height: 200px; padding: 1.5rem;
  border: 1px solid var(--border-color); border-radius: 1.35rem; background-color: var(--bg-secondary);
  background-image: linear-gradient(135deg, color-mix(in srgb, var(--accent) 7%, var(--bg-secondary)), var(--bg-secondary));
  text-decoration: none; overflow: hidden; transition: transform .25s ease, border-color .25s ease, box-shadow .25s ease;
}
.module-card:hover { transform: translateY(-5px); border-color: color-mix(in srgb, var(--accent) 50%, transparent); box-shadow: var(--shadow-card-hover); }
.module-card--featured { background-image: linear-gradient(145deg, color-mix(in srgb, var(--accent) 12%, var(--bg-secondary)), var(--bg-secondary)); border-color: color-mix(in srgb, var(--accent) 40%, transparent); }

.card-glow { position: absolute; top: -50px; right: -50px; width: 140px; height: 140px; background: radial-gradient(circle, color-mix(in srgb, var(--accent) 18%, transparent), transparent 70%); opacity: 0; transition: opacity .3s ease; pointer-events: none; }
.module-card:hover .card-glow { opacity: 1; }

.module-symbol { position: relative; overflow: hidden; display: grid; place-items: center; width: 48px; height: 48px; border: 1px solid color-mix(in srgb, var(--accent) 20%, var(--border-color)); border-radius: 14px; color: var(--accent); background: var(--accent-soft); font-size: 1.35rem; transition: transform .25s ease, background .25s ease, color .25s ease; }
.module-card:hover .module-symbol { color: var(--accent-contrast); background: var(--accent); transform: scale(1.08) rotate(-4deg); }

/* ===== Efectos de los íconos de las tarjetas ===== */
/* Desfase por tarjeta (--k) para que el brillo corra como una ola por la grilla */
.module-card:nth-child(2)  { --k: 1; }
.module-card:nth-child(3)  { --k: 2; }
.module-card:nth-child(4)  { --k: 3; }
.module-card:nth-child(5)  { --k: 4; }
.module-card:nth-child(6)  { --k: 5; }
.module-card:nth-child(7)  { --k: 6; }
.module-card:nth-child(8)  { --k: 7; }
.module-card:nth-child(9)  { --k: 8; }
.module-card:nth-child(10) { --k: 9; }

/* Brillo diagonal que cruza el ícono cada 5 s */
.module-symbol::before {
  content: ''; position: absolute; top: -10%; bottom: -10%; left: 0; width: 45%; z-index: 1; pointer-events: none;
  background: linear-gradient(100deg, transparent, var(--glint), transparent);
  transform: translateX(-150%) skewX(-20deg);
  animation: symbolGlint 5s ease-in-out infinite;
  animation-delay: calc(var(--k, 0) * .7s);
}
@keyframes symbolGlint {
  0%        { transform: translateX(-150%) skewX(-20deg); }
  24%, 100% { transform: translateX(330%) skewX(-20deg); }
}

/* Haz de luz que recorre el borde del ícono (--beam-angle se registra en style.css) */
.module-symbol::after {
  content: ''; position: absolute; inset: 0; padding: 2px; border-radius: inherit; pointer-events: none;
  background: conic-gradient(from var(--beam-angle), transparent 0 68%, color-mix(in srgb, var(--accent) 40%, transparent) 88%, var(--accent) 98%, transparent 100%);
  -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
  -webkit-mask-composite: xor;
  mask-composite: exclude;
  animation: symbolBeam 5s linear infinite;
  animation-delay: calc(var(--k, 0) * -1.2s);
  transition: opacity .25s ease;
}
.module-card:hover .module-symbol::after { opacity: 0; }
@keyframes symbolBeam { to { --beam-angle: 360deg; } }

@media (prefers-reduced-motion: reduce) {
  .module-symbol::before, .module-symbol::after { animation: none !important; display: none; }
}

.module-action { display: inline-flex; align-items: center; justify-content: space-between; padding-top: .85rem; border-top: 1px solid color-mix(in srgb, var(--border-color) 50%, transparent); color: var(--accent); font-size: .75rem; font-weight: 800; }
.module-action i { font-size: .95rem; transition: transform .2s ease; }
.module-card:hover .module-action i { transform: translateX(4px); }

.anim-rise { animation: rise .58s cubic-bezier(.22, 1, .36, 1) backwards; animation-delay: var(--d, 0ms); }
@keyframes rise { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: translateY(0); } }
@keyframes rotate { to { transform: rotate(360deg); } }
/* ===== Corazón de bienvenida ===== */
.heart-ring { animation: rotate 36s linear infinite; }

/* Giro 3D (cada 7 s) + latido de dos golpes. -rotate-7 usa la propiedad `rotate`
   y el latido usa `scale`, así que las tres animaciones se componen sin pisarse. */
.heart-tile { animation: heartSpin 7s ease-in-out 1s infinite, heartBeat 1.8s ease-in-out infinite; }
.heart-tile::after {
  content: ''; position: absolute; inset: 0; border-radius: inherit;
  border: 2px solid var(--accent); opacity: 0; pointer-events: none;
  animation: heartRipple 1.8s ease-out infinite;
}
@keyframes heartSpin {
  0%        { transform: perspective(500px) rotateY(0deg); }
  22%, 100% { transform: perspective(500px) rotateY(360deg); }
}
@keyframes heartBeat {
  0%, 56%, 100% { scale: 1; }
  14%           { scale: 1.12; }
  28%           { scale: 1; }
  42%           { scale: 1.08; }
}
@keyframes heartRipple {
  0%        { opacity: .55; transform: scale(1); }
  70%, 100% { opacity: 0; transform: scale(1.75); }
}

/* Satélites que recorren el anillo sin quedar de cabeza (parten de las posiciones originales) */
.heart-orbit { transform: rotate(49deg); animation: heartOrbit 26s linear infinite; }
.orbit-sat { position: absolute; left: 50%; margin-left: -17px; transform: rotate(-49deg); animation: heartOrbitInv 26s linear infinite; }
.orbit-sat--a { top: -17px; }
.orbit-sat--b { bottom: -17px; }
@keyframes heartOrbit    { from { transform: rotate(49deg); }  to { transform: rotate(409deg); } }
@keyframes heartOrbitInv { from { transform: rotate(-49deg); } to { transform: rotate(-409deg); } }

@media (prefers-reduced-motion: reduce) {
  .heart-ring, .heart-tile, .heart-tile::after, .heart-orbit, .orbit-sat { animation: none !important; }
  .heart-tile::after { display: none; }
}
</style>
<template>
  <div 
    @mousemove="handleMouseMove"
    class="fixed inset-0 w-full min-h-screen bg-hospital-primary text-hospital-text flex items-center justify-center p-4 sm:p-6 box-border font-sans overflow-x-hidden overflow-y-auto relative selection:bg-hospital-accent selection:text-hospital-on-accent transition-colors duration-500"
  >
    <!-- 1. FONDO ANIMADO  -->
    <div class="absolute inset-0 app-grid opacity-50 pointer-events-none"></div>

    <!-- Foco del mouse  -->
    <div 
      class="pointer-events-none fixed inset-0 transition-opacity duration-300 z-0"
      :style="{
        background: `radial-gradient(800px circle at ${mouseX}px ${mouseY}px, color-mix(in srgb, var(--accent) 14%, transparent), transparent 55%)`
      }"
    ></div>

    <div class="absolute -top-20 -left-20 w-96 h-96 bg-hospital-accent/20 rounded-full blur-[120px] pointer-events-none animate-float-slow z-0"></div>
    <div class="absolute -bottom-20 -right-20 w-[30rem] h-[30rem] bg-hospital-border/60 rounded-full blur-[150px] pointer-events-none animate-float-reverse z-0"></div>

    <!-- 2. TARJETA PRINCIPAL DE ACCESO -->
    <main class="login-card w-full max-w-5xl bg-hospital-secondary/95 backdrop-blur-2xl border border-hospital-border/80 rounded-3xl p-6 sm:p-8 md:p-12 shadow-[0_30px_90px_rgba(0,0,0,0.65)] box-border relative z-10 transition-all duration-300 my-auto hover:border-hospital-accent/40">
      
      <!-- Efecto de brillo superior  -->
      <div class="top-beam absolute top-0 left-1/2 -translate-x-1/2 w-3/4 h-[2px] overflow-hidden bg-gradient-to-r from-transparent via-hospital-accent to-transparent opacity-70" aria-hidden="true"></div>

      <div class="relative z-[1] grid grid-cols-1 md:grid-cols-12 gap-8 md:gap-12 items-center">
        
        <!-- COLUMNA IZQUIERDA -->
        <div class="md:col-span-5 flex flex-col items-center md:items-start text-center md:text-left pb-6 md:pb-0 md:pr-6 border-b md:border-b-0 md:border-r border-hospital-border/60">
          
          <!-- Contenedor del Logo -->
          <div class="in-pop relative group mb-6" style="--d: 0">
            <div class="logo-halo absolute -inset-2 bg-gradient-to-tr from-hospital-accent/40 to-transparent rounded-3xl blur-xl opacity-60 group-hover:opacity-100 transition duration-500"></div>
            <div class="relative w-28 h-28 sm:w-36 sm:h-36 flex items-center justify-center rounded-3xl bg-hospital-primary/90 border border-hospital-border shadow-2xl backdrop-blur-md p-5 transition-all duration-500 group-hover:scale-105 group-hover:border-hospital-accent/60">
              <img :src="currentHospitalLogo" alt="Logo Hospital" class="w-full h-full object-contain filter drop-shadow-[0_0_12px_rgba(59,244,199,0.35)] transition-all duration-300" />
            </div>
          </div>
          
          <div class="in-item space-y-2" style="--d: 1">
            <h3 class="font-extrabold text-hospital-strong text-2xl sm:text-4xl tracking-tight m-0">Gestión Hospital</h3>
            <p class="text-hospital-accent text-xs uppercase tracking-[0.25em] font-bold m-0 opacity-95 pt-1">
              Servicio de Alimentación
            </p>
          </div>

          <p class="in-item text-xs sm:text-sm text-hospital-subtle leading-relaxed m-0 mt-4 max-w-xs" style="--d: 2">
            Sistema integral para el control automatizado de raciones, menús clínicos, cupos y trazabilidad de entregas.
          </p>
        </div>

        <!-- COLUMNA DERECHA: Formulario y Opciones de Acceso -->
        <div class="md:col-span-7 flex flex-col justify-center">
          
          <!-- Encabezado de la Sección -->
          <div class="in-item mb-6" style="--d: 2">
            <h2 class="text-hospital-strong font-bold text-2xl tracking-tight m-0">Iniciar Sesión</h2>
            <p class="text-xs sm:text-sm text-hospital-subtle m-0 mt-1">Ingresa tus datos o utiliza tu cuenta institucional</p>
          </div>

          <!-- Alerta de error animada -->
          <transition name="alert">
            <div v-if="authStore.error || errorMessage" class="mb-5">
              <div class="alert-card flex items-start p-4 rounded-2xl bg-red-950/90 text-red-200 border-l-4 border-red-600 shadow-xl" role="alert">
                <i class="bi bi-exclamation-triangle-fill text-lg mr-3 leading-none text-red-500 mt-0.5"></i>
                <div class="flex-grow">
                  <span class="block text-[11px] uppercase tracking-wider font-bold mb-0.5 opacity-90">Atención</span>
                  <p class="text-xs sm:text-sm m-0 leading-normal">{{ authStore.error || errorMessage }}</p>
                </div>
                <button type="button" class="bg-transparent border-none text-inherit text-lg cursor-pointer opacity-70 hover:opacity-100 transition-opacity ml-2" @click="clearError" aria-label="Cerrar">&times;</button>
              </div>
            </div>
          </transition>

          <!-- Formulario Tradicional -->
          <form @submit.prevent="handleLogin" class="space-y-4 sm:space-y-5">
            <div class="in-item group" style="--d: 3">
              <label for="email" class="block text-xs font-bold text-hospital-subtle mb-1.5 sm:mb-2 uppercase tracking-wider group-focus-within:text-hospital-accent transition-colors">
                Correo Electrónico
              </label>
              <div class="relative">
                <span class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none text-hospital-muted group-focus-within:text-hospital-accent transition-colors text-base">
                  <i class="bi bi-envelope"></i>
                </span>
                <input 
                  v-model="email" 
                  type="email" 
                  id="email"
                  class="w-full bg-hospital-primary/90 border border-hospital-border text-hospital-strong rounded-2xl pl-11 pr-4 py-3 sm:py-3.5 text-sm sm:text-base box-border transition-all focus:outline-none focus:border-hospital-accent focus:ring-4 focus:ring-hospital-accent/20 placeholder:text-hospital-muted shadow-inner" 
                  required 
                  placeholder="usuario@hospital.gov.ar"
                />
              </div>
            </div>

            <div class="in-item group" style="--d: 4">
              <label for="contrasena" class="block text-xs font-bold text-hospital-subtle mb-1.5 sm:mb-2 uppercase tracking-wider group-focus-within:text-hospital-accent transition-colors">
                Contraseña
              </label>
              <div class="relative">
                <span class="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none text-hospital-muted group-focus-within:text-hospital-accent transition-colors text-base">
                  <i class="bi bi-lock"></i>
                </span>
                <input 
                  v-model="password" 
                  :type="showPassword ? 'text' : 'password'" 
                  id="contrasena"
                  class="w-full bg-hospital-primary/90 border border-hospital-border text-hospital-strong rounded-2xl pl-11 pr-12 py-3 sm:py-3.5 text-sm sm:text-base box-border transition-all focus:outline-none focus:border-hospital-accent focus:ring-4 focus:ring-hospital-accent/20 placeholder:text-hospital-muted shadow-inner" 
                  required 
                  placeholder="••••••••"
                />
                <button 
                  type="button"
                  @click="showPassword = !showPassword"
                  class="absolute inset-y-0 right-0 pr-4 flex items-center text-hospital-muted hover:text-hospital-accent transition-colors bg-transparent border-none cursor-pointer"
                  tabindex="-1"
                  aria-label="Mostrar u ocultar contraseña"
                >
                  <i :class="showPassword ? 'bi bi-eye-slash' : 'bi bi-eye'" class="text-lg"></i>
                </button>
              </div>
            </div>

            <button 
              type="submit" 
              :disabled="authStore.loading"
              style="--d: 5"
              class="btn-sheen in-item relative overflow-hidden w-full bg-hospital-accent border border-hospital-accent text-hospital-on-accent font-bold py-3.5 sm:py-4 px-6 rounded-2xl text-sm sm:text-base cursor-pointer transition-all duration-300 hover:bg-hospital-accent-hover hover:shadow-[0_0_25px_rgba(59,244,199,0.4)] active:scale-[0.98] disabled:opacity-50 flex items-center justify-center gap-2.5 mt-2 sm:mt-4 shadow-xl"
            >
              <i v-if="authStore.loading" class="bi bi-arrow-repeat animate-spin text-lg"></i>
              <span v-if="authStore.loading">Autenticando...</span>
              <span v-else>Ingresar con Credenciales</span>
            </button>
          </form>

          <div class="in-item flex items-center my-4 sm:my-5" style="--d: 6">
            <div class="flex-grow border-t border-hospital-border"></div>
            <span class="px-3 text-[11px] text-hospital-muted uppercase tracking-widest font-semibold">o continuar con</span>
            <div class="flex-grow border-t border-hospital-border"></div>
          </div>

          <!-- Botón de Google Login  -->
          <div class="in-item relative w-full group" style="--d: 7">
            <div class="w-full bg-hospital-primary/90 border border-hospital-border text-hospital-strong font-medium py-3.5 px-6 rounded-2xl text-sm sm:text-base transition-all duration-300 group-hover:bg-hospital-border/40 group-hover:border-hospital-accent/50 group-active:scale-[0.98] flex items-center justify-center gap-3 shadow-md">
              <i class="bi bi-google text-hospital-accent text-lg group-hover:scale-110 transition-transform"></i>
              <span>Iniciar sesión con Google</span>
            </div>

            <div 
              ref="googleButtonRef" 
              class="absolute inset-0 opacity-0 overflow-hidden rounded-2xl cursor-pointer [&>div]:w-full [&>div]:h-full [&_iframe]:!w-full [&_iframe]:!h-full"
            ></div>
          </div>

          <div class="in-item mt-5 flex justify-center" style="--d: 8">
            <button
              type="button"
              @click="showHelpModal = true"
              class="inline-flex items-center gap-1.5 text-xs text-hospital-muted hover:text-hospital-accent transition-colors bg-transparent border-none cursor-pointer py-1 px-2 rounded-lg"
              aria-label="Ayuda con credenciales"
            >
              <i class="bi bi-question-circle text-sm"></i>
              <span>¿Olvidaste tus credenciales?</span>
            </button>
          </div>

        </div>
      </div>

    </main>
    <!-- Modal de ayuda -->
    <Teleport to="body">
      <Transition name="modal">
        <div
          v-if="showHelpModal"
          @click.self="showHelpModal = false"
          class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70 backdrop-blur-sm"
        >
          <div class="modal-card bg-hospital-secondary border border-hospital-border rounded-3xl shadow-2xl w-full max-w-md p-6 sm:p-8 text-center space-y-5 text-hospital-text">
            <div class="w-16 h-16 mx-auto rounded-2xl bg-hospital-soft border border-hospital-border text-hospital-accent flex items-center justify-center">
              <i class="bi bi-question-circle-fill text-3xl"></i>
            </div>

            <div class="space-y-2">
              <h3 class="text-hospital-strong font-bold text-lg m-0">Recuperación de acceso</h3>
              <p class="text-sm text-hospital-subtle leading-relaxed m-0">
                Si olvidaste tus credenciales, por favor comunicate con el administrador del sistema para restablecer tu cuenta.
              </p>
            </div>

            <button
              type="button"
              @click="showHelpModal = false"
              class="w-full py-3 text-sm font-bold rounded-xl bg-hospital-accent text-hospital-on-accent hover:bg-hospital-accent-hover transition-all cursor-pointer active:scale-95 border-none"
            >
              Entendido
            </button>
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { useRouter, useRoute } from 'vue-router';
import { useAuthStore } from '../../stores/authStore';

import logoOscuro from '../../assets/hospital-icon-animado-oscuro.svg';
import logoClaro from '../../assets/hospital-icon-animado-claro.svg';

const router = useRouter();
const route = useRoute();
const authStore = useAuthStore();

// Ruta a la que volver después del login: solo rutas internas ("/x", no "//host")
const destinoPostLogin = () => {
  const redirect = route.query.redirect;
  if (typeof redirect === 'string' && redirect.startsWith('/') && !redirect.startsWith('//')) {
    return redirect;
  }
  return '/';
};

const email = ref('');
const password = ref('');
const showPassword = ref(false);
const errorMessage = ref('');
const googleButtonRef = ref(null);
const showHelpModal = ref(false);
const mouseX = ref(0);
const mouseY = ref(0);

// Sincronización automática del logo animado según el tema activo (light/dark)
const currentHospitalLogo = computed(() => {
  const isLight = document.documentElement.getAttribute('data-theme') === 'light';
  return isLight ? logoClaro : logoOscuro;
});

const handleMouseMove = (e) => {
  mouseX.value = e.clientX;
  mouseY.value = e.clientY;
};

const clearError = () => {
  authStore.error = null;
  errorMessage.value = '';
};

onMounted(() => {
  if (window.google) {
    window.google.accounts.id.initialize({
      client_id: import.meta.env.VITE_GOOGLE_CLIENT_ID,
      callback: handleCredentialResponse
    });

    if (googleButtonRef.value) {
      window.google.accounts.id.renderButton(
        googleButtonRef.value,
        { 
          theme: 'filled_black', 
          size: 'large', 
          width: 400,
          text: 'continue_with'
        }
      );
    }
  }
});

const handleLogin = async () => {
  try {
    clearError();
    const success = await authStore.login({
      email: email.value,
      password: password.value
    });

    if (success) {
      await router.push(destinoPostLogin());
    }
  } catch (err) {
    errorMessage.value = typeof err === 'string' ? err : 'Credenciales inválidas';
  }
};

const handleCredentialResponse = async (response) => {
  try {
    clearError();
    const success = await authStore.loginWithGoogle(response.credential);

    if (success) {
      await router.push(destinoPostLogin());
    }
  } catch (err) {
    errorMessage.value = typeof err === 'string' ? err : 'Error al autenticar con la cuenta de Google';
  }
};
</script>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

@keyframes floatSlow {
  0%, 100% {
    transform: translate(0, 0) scale(1);
  }
  50% {
    transform: translate(35px, -30px) scale(1.08);
  }
}

@keyframes floatReverse {
  0%, 100% {
    transform: translate(0, 0) scale(1);
  }
  50% {
    transform: translate(-40px, 30px) scale(1.05);
  }
}

.animate-float-slow {
  animation: floatSlow 10s ease-in-out infinite;
}

.animate-float-reverse {
  animation: floatReverse 12s ease-in-out infinite;
}
/* ==========================================
   EFECTOS DE LA TARJETA DE ACCESO
   --sheen-pos y --beam-angle están registradas con @property en style.css
   ========================================== */

/* Entrada orquestada: tarjeta, logo y luego el contenido en cascada */
.login-card { animation: cardIn 0.8s cubic-bezier(0.16, 1, 0.3, 1) backwards; }
.in-item {
  animation: itemIn 0.6s cubic-bezier(0.16, 1, 0.3, 1) backwards;
  animation-delay: calc(var(--d, 0) * 80ms + 250ms);
}
.in-pop {
  animation: popIn 0.7s cubic-bezier(0.34, 1.56, 0.64, 1) backwards;
  animation-delay: calc(var(--d, 0) * 80ms + 250ms);
}
@keyframes cardIn {
  from { opacity: 0; transform: translateY(24px) scale(0.98); }
  to   { opacity: 1; transform: none; }
}
@keyframes itemIn {
  from { opacity: 0; transform: translateY(14px); }
  to   { opacity: 1; transform: none; }
}
@keyframes popIn {
  from { opacity: 0; transform: scale(0.6) rotate(-8deg); }
  to   { opacity: 1; transform: none; }
}

/* Haz de luz que recorre el borde de la tarjeta */
.login-card::before {
  content: '';
  position: absolute;
  inset: -1px;
  padding: 1px;
  border-radius: inherit;
  pointer-events: none;
  background: conic-gradient(
    from var(--beam-angle),
    transparent 0%,
    transparent 72%,
    color-mix(in srgb, var(--accent) 35%, transparent) 88%,
    var(--accent) 98%,
    transparent 100%
  );
  -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
  -webkit-mask-composite: xor;
  mask-composite: exclude;
  animation: beamSpin 7s linear infinite;
}
@keyframes beamSpin {
  to { --beam-angle: 360deg; }
}

/* Barrida de luz sobre la tarjeta, cada ~11 s (queda detrás del contenido) */
.login-card::after {
  content: '';
  position: absolute;
  inset: 0;
  z-index: 0;
  border-radius: inherit;
  pointer-events: none;
  background: linear-gradient(115deg, transparent 46%, var(--sweep) 50%, transparent 54%);
  background-size: 300% 100%;
  background-repeat: no-repeat;
  background-position: var(--sheen-pos) 0;
  animation: loginSheen 11s ease-in-out 2s infinite;
}
@keyframes loginSheen {
  0%        { --sheen-pos: 100%; }
  18%, 100% { --sheen-pos: 0%; }
}

/* Destello que corre por la línea superior */
.top-beam::after {
  content: '';
  position: absolute;
  inset-block: 0;
  left: 0;
  width: 30%;
  background: linear-gradient(90deg, transparent, #fff, transparent);
  animation: beamRun 4.5s ease-in-out 1.5s infinite;
}
@keyframes beamRun {
  from { transform: translateX(-100%); }
  60%, 100% { transform: translateX(340%); }
}

/* Halo del logo que respira */
.logo-halo { animation: haloBreath 4.5s ease-in-out infinite; }
@keyframes haloBreath {
  0%, 100% { transform: scale(1); }
  50%      { transform: scale(1.1); }
}

/* Brillo periódico sobre el botón principal */
.btn-sheen::after {
  content: '';
  position: absolute;
  inset-block: 0;
  left: 0;
  width: 35%;
  background: linear-gradient(100deg, transparent, rgba(255, 255, 255, 0.4), transparent);
  transform: translateX(-130%) skewX(-18deg);
  pointer-events: none;
  animation: btnShine 7s ease-in-out 3s infinite;
}
.btn-sheen:disabled::after { display: none; }
@keyframes btnShine {
  0%        { transform: translateX(-130%) skewX(-18deg); }
  22%, 100% { transform: translateX(380%) skewX(-18deg); }
}

/* Alerta de error: entra y sacude una vez */
.alert-enter-active { animation: alertIn 0.55s cubic-bezier(0.34, 1.3, 0.64, 1); }
.alert-leave-active { transition: opacity 0.25s ease, transform 0.25s ease; }
.alert-leave-to { opacity: 0; transform: translateY(-6px); }
@keyframes alertIn {
  0%   { opacity: 0; transform: translateY(-10px); }
  40%  { opacity: 1; transform: translateX(0); }
  55%  { transform: translateX(-6px); }
  70%  { transform: translateX(6px); }
  85%  { transform: translateX(-3px); }
  100% { transform: translateX(0); }
}

/* Modal de ayuda */
.modal-enter-active,
.modal-leave-active { transition: opacity 0.25s ease; }
.modal-enter-from,
.modal-leave-to { opacity: 0; }
.modal-enter-active .modal-card { animation: modalIn 0.4s cubic-bezier(0.34, 1.4, 0.64, 1); }
.modal-leave-active .modal-card { animation: modalOut 0.2s ease-in forwards; }
@keyframes modalIn {
  from { opacity: 0; transform: translateY(16px) scale(0.95); }
  to   { opacity: 1; transform: none; }
}
@keyframes modalOut {
  to { opacity: 0; transform: translateY(8px) scale(0.97); }
}

@media (prefers-reduced-motion: reduce) {
  .login-card, .login-card::before, .login-card::after, .in-item, .in-pop,
  .top-beam::after, .logo-halo, .btn-sheen::after,
  .alert-enter-active, .modal-enter-active .modal-card, .modal-leave-active .modal-card {
    animation: none !important;
  }
  .login-card::before, .login-card::after, .top-beam::after, .btn-sheen::after { display: none; }
}
</style>
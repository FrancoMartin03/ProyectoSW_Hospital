<template>
  <div 
    @mousemove="handleMouseMove"
    class="fixed inset-0 w-full min-h-screen bg-hospital-primary text-hospital-text flex items-center justify-center p-4 sm:p-6 box-border font-sans overflow-y-auto relative selection:bg-hospital-accent selection:text-hospital-on-accent transition-colors duration-300"
  >
    <!-- 1. FONDO ANIMADO INTERACTIVO -->
    <div class="absolute inset-0 app-grid pointer-events-none"></div>

    <div 
      class="pointer-events-none fixed inset-0 transition-opacity duration-300"
      :style="{
        background: `radial-gradient(600px circle at ${mouseX}px ${mouseY}px, var(--spotlight), transparent 40%)`
      }"
    ></div>

    <div class="absolute top-10 left-10 w-64 h-64 bg-hospital-accent/10 rounded-full blur-[90px] pointer-events-none animate-float-slow"></div>
    <div class="absolute bottom-10 right-10 w-80 h-80 bg-hospital-border/40 rounded-full blur-[110px] pointer-events-none animate-float-reverse"></div>
    <div class="absolute top-1/2 left-1/3 w-48 h-48 bg-hospital-accent/5 rounded-full blur-[80px] pointer-events-none animate-pulse"></div>

    <!-- 2. TARJETA PRINCIPAL HORIZONTAL -->
    <main class="w-full max-w-4xl bg-hospital-secondary/90 backdrop-blur-xl border border-hospital-border rounded-2xl p-6 sm:p-8 md:p-10 shadow-2xl box-border relative z-10 transition-all duration-300 my-auto hover:border-hospital-accent/30">
      
      <div class="grid grid-cols-1 md:grid-cols-12 gap-6 md:gap-10 items-center">
        
        <!-- COLUMNA IZQUIERDA: Branding y Logo Animado Sincronizado y Más Grande -->
        <div class="md:col-span-5 flex flex-col items-center md:items-start text-center md:text-left pb-4 md:pb-0 md:pr-6">
          <div class="w-28 h-28 sm:w-32 sm:h-32 mb-5 flex items-center justify-center rounded-3xl bg-hospital-primary/80 border border-hospital-border shadow-inner group transition-all duration-500 hover:scale-105 hover:border-hospital-accent/60 hover:shadow-xl p-4">
            <img :src="currentHospitalLogo" alt="Logo Hospital" class="w-full h-full object-contain filter drop-shadow-md transition-all duration-300" />
          </div>
          
          <h3 class="font-bold text-hospital-strong text-2xl sm:text-3xl mb-1.5 tracking-tight">Gestión Hospital</h3>
          <p class="text-hospital-accent text-xs uppercase tracking-widest font-semibold m-0 opacity-90 mb-4">
            Servicio de Alimentación
          </p>

          <p class="hidden md:block text-xs text-hospital-muted leading-relaxed m-0">
            Sistema integral para el control de raciones, menús, cupos y entregas hospitalarias.
          </p>
        </div>

        <!-- COLUMNA DERECHA: Formulario y Acciones -->
        <div class="md:col-span-7 flex flex-col justify-center">
          
          <!-- Alerta de error animada -->
          <transition name="fade">
            <div v-if="authStore.error || errorMessage" class="mb-4">
              <div class="flex items-start p-3.5 rounded-xl bg-red-950/90 text-red-200 border-l-4 border-red-600 shadow-lg" role="alert">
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
          <form @submit.prevent="handleLogin" class="space-y-4">
            <div class="group">
              <label for="email" class="block text-xs font-bold text-hospital-subtle mb-1.5 uppercase tracking-wide group-focus-within:text-hospital-accent transition-colors">
                Correo Electrónico
              </label>
              <div class="relative">
                <span class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-hospital-muted group-focus-within:text-hospital-accent transition-colors">
                  <i class="bi bi-envelope"></i>
                </span>
                <input 
                  v-model="email" 
                  type="email" 
                  id="email"
                  class="w-full bg-hospital-primary/90 border border-hospital-border text-hospital-strong rounded-xl pl-10 pr-4 py-3 text-sm sm:text-base box-border transition-all focus:outline-none focus:border-hospital-accent focus:ring-4 focus:ring-hospital-accent/15 placeholder:text-hospital-muted" 
                  required 
                  placeholder="usuario@hospital.gov.ar"
                />
              </div>
            </div>

            <div class="group">
              <label for="contrasena" class="block text-xs font-bold text-hospital-subtle mb-1.5 uppercase tracking-wide group-focus-within:text-hospital-accent transition-colors">
                Contraseña
              </label>
              <div class="relative">
                <span class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-hospital-muted group-focus-within:text-hospital-accent transition-colors">
                  <i class="bi bi-lock"></i>
                </span>
                <input 
                  v-model="password" 
                  :type="showPassword ? 'text' : 'password'" 
                  id="contrasena"
                  class="w-full bg-hospital-primary/90 border border-hospital-border text-hospital-strong rounded-xl pl-10 pr-11 py-3 text-sm sm:text-base box-border transition-all focus:outline-none focus:border-hospital-accent focus:ring-4 focus:ring-hospital-accent/15 placeholder:text-hospital-muted" 
                  required 
                  placeholder="••••••••"
                />
                <button 
                  type="button"
                  @click="showPassword = !showPassword"
                  class="absolute inset-y-0 right-0 pr-3.5 flex items-center text-hospital-muted hover:text-hospital-accent transition-colors bg-transparent border-none cursor-pointer"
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
              class="w-full bg-hospital-accent border border-hospital-accent text-hospital-on-accent font-bold py-3 px-6 rounded-xl text-sm sm:text-base cursor-pointer transition-all duration-200 hover:bg-hospital-accent-hover hover:shadow-lg active:scale-[0.98] disabled:opacity-50 flex items-center justify-center gap-2 mt-2 shadow-md"
            >
              <i v-if="authStore.loading" class="bi bi-arrow-repeat animate-spin text-lg"></i>
              <span v-if="authStore.loading">Autenticando...</span>
              <span v-else>Ingresar con Credenciales</span>
            </button>
          </form>

          <!-- Separador compacto -->
          <div class="flex items-center my-4">
            <div class="flex-grow border-t border-hospital-border"></div>
            <span class="px-3 text-[11px] text-hospital-muted uppercase tracking-widest font-semibold">o continuar con</span>
            <div class="flex-grow border-t border-hospital-border"></div>
          </div>

          <!-- Botón de Google Login Estilizado con Overlay Oficial -->
          <div class="relative w-full group">
            <div class="w-full bg-hospital-primary/90 border border-hospital-border text-hospital-strong font-medium py-3 px-6 rounded-xl text-sm sm:text-base transition-all duration-200 group-hover:bg-hospital-border/40 group-hover:border-hospital-accent/50 group-active:scale-[0.98] flex items-center justify-center gap-3 shadow-sm">
              <i class="bi bi-google text-hospital-accent text-lg group-hover:scale-110 transition-transform"></i>
              <span>Iniciar sesión con Google</span>
            </div>

            <div 
              ref="googleButtonRef" 
              class="absolute inset-0 opacity-0 overflow-hidden rounded-xl cursor-pointer [&>div]:w-full [&>div]:h-full [&_iframe]:!w-full [&_iframe]:!h-full"
            ></div>
          </div>

        </div>
      </div>

    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '../../stores/authStore';
import logoOscuro from '../../assets/hospital-icon-animado-oscuro.svg';
import logoClaro from '../../assets/hospital-icon-animado-claro.svg';

const router = useRouter();
const authStore = useAuthStore();

const email = ref('');
const password = ref('');
const showPassword = ref(false);
const errorMessage = ref('');
const googleButtonRef = ref(null);

const mouseX = ref(0);
const mouseY = ref(0);

// Propiedad computada que detecta si el documento está en modo claro u oscuro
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
      await router.push('/');     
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
      await router.push('/');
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
    transform: translate(30px, -25px) scale(1.08);
  }
}

@keyframes floatReverse {
  0%, 100% {
    transform: translate(0, 0) scale(1);
  }
  50% {
    transform: translate(-35px, 25px) scale(1.05);
  }
}

.animate-float-slow {
  animation: floatSlow 9s ease-in-out infinite;
}

.animate-float-reverse {
  animation: floatReverse 11s ease-in-out infinite;
}
</style>
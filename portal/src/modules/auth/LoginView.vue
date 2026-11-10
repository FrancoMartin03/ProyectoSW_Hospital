<template>
  <div 
    @mousemove="handleMouseMove"
    class="fixed inset-0 w-full min-h-screen bg-[#051614] text-[#e2e8f0] flex items-center justify-center p-4 sm:p-6 box-border font-sans overflow-y-auto relative selection:bg-[#3bf4c7] selection:text-[#051614]"
  >
    <!-- 1. FONDO ANIMADO INTERACTIVO -->
    <div class="absolute inset-0 bg-[linear-gradient(to_right,#164e4b22_1px,transparent_1px),linear-gradient(to_bottom,#164e4b22_1px,transparent_1px)] bg-[size:40px_40px] [mask-image:radial-gradient(ellipse_80%_80%_at_50%_50%,#000_60%,transparent_100%)] pointer-events-none"></div>

    <div 
      class="pointer-events-none fixed inset-0 transition-opacity duration-300"
      :style="{
        background: `radial-gradient(600px circle at ${mouseX}px ${mouseY}px, rgba(59, 244, 199, 0.08), transparent 40%)`
      }"
    ></div>

    <div class="absolute top-10 left-10 w-64 h-64 bg-[#3bf4c7]/10 rounded-full blur-[90px] pointer-events-none animate-float-slow"></div>
    <div class="absolute bottom-10 right-10 w-80 h-80 bg-[#164e4b]/40 rounded-full blur-[110px] pointer-events-none animate-float-reverse"></div>
    <div class="absolute top-1/2 left-1/3 w-48 h-48 bg-[#22d3a7]/5 rounded-full blur-[80px] pointer-events-none animate-pulse"></div>

    <!-- 2. TARJETA PRINCIPAL HORIZONTAL -->
    <main class="w-full max-w-4xl bg-[#0d3330]/85 backdrop-blur-xl border border-[#164e4b] rounded-2xl p-6 sm:p-8 md:p-10 shadow-[0_25px_60px_rgba(0,0,0,0.75)] box-border relative z-10 transition-all duration-300 my-auto hover:border-[#3bf4c7]/30">
      
      <div class="grid grid-cols-1 md:grid-cols-12 gap-6 md:gap-10 items-center">
        
        <!-- COLUMNA IZQUIERDA: Branding y Logo Animado -->
        <div class="md:col-span-5 flex flex-col items-center md:items-start text-center md:text-left pb-4 md:pb-0 md:pr-6">
          <div class="w-20 h-20 sm:w-24 sm:h-24 mb-4 flex items-center justify-center rounded-2xl bg-[#051614]/80 border border-[#164e4b] shadow-inner group transition-all duration-500 hover:scale-105 hover:border-[#3bf4c7]/60 hover:shadow-[0_0_25px_rgba(59,244,199,0.2)] p-3">
            <img :src="hospitalLogo" alt="Logo Hospital" class="w-full h-full object-contain filter drop-shadow-[0_0_10px_rgba(59,244,199,0.35)]" />
          </div>
          
          <h3 class="font-bold text-white text-2xl sm:text-3xl mb-1.5 tracking-tight">Gestión Hospital</h3>
          <p class="text-[#3bf4c7] text-xs uppercase tracking-widest font-semibold m-0 opacity-90 mb-4">
            Servicio de Alimentación
          </p>

          <p class="hidden md:block text-xs text-[#94a3b8] leading-relaxed m-0">
            Plataforma integral para el control de raciones, menús, cupos y entregas hospitalarias.
          </p>
        </div>

        <!-- COLUMNA DERECHA: Formulario y Acciones -->
        <div class="md:col-span-7 flex flex-col justify-center">
          
          <!-- Alerta de error animada -->
          <transition name="fade">
            <div v-if="authStore.error || errorMessage" class="mb-4">
              <div class="flex items-start p-3.5 rounded-xl bg-[#3b0d0d]/90 text-[#ffb3b3] border-l-4 border-[#dc3545] shadow-lg" role="alert">
                <i class="bi bi-exclamation-triangle-fill text-lg mr-3 leading-none text-[#dc3545] mt-0.5"></i>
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
              <label for="email" class="block text-xs font-bold text-[#cbd5e1] mb-1.5 uppercase tracking-wide group-focus-within:text-[#3bf4c7] transition-colors">
                Correo Electrónico
              </label>
              <div class="relative">
                <span class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-[#64748b] group-focus-within:text-[#3bf4c7] transition-colors">
                  <i class="bi bi-envelope"></i>
                </span>
                <input 
                  v-model="email" 
                  type="email" 
                  id="email"
                  class="w-full bg-[#061c1a]/90 border border-[#164e4b] text-[#e2e8f0] rounded-xl pl-10 pr-4 py-3 text-sm sm:text-base box-border transition-all focus:outline-none focus:border-[#3bf4c7] focus:ring-4 focus:ring-[#3bf4c7]/15 placeholder:text-[#64748b]" 
                  required 
                  placeholder="usuario@hospital.gov.ar"
                />
              </div>
            </div>

            <div class="group">
              <label for="contrasena" class="block text-xs font-bold text-[#cbd5e1] mb-1.5 uppercase tracking-wide group-focus-within:text-[#3bf4c7] transition-colors">
                Contraseña
              </label>
              <div class="relative">
                <span class="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none text-[#64748b] group-focus-within:text-[#3bf4c7] transition-colors">
                  <i class="bi bi-lock"></i>
                </span>
                <input 
                  v-model="password" 
                  :type="showPassword ? 'text' : 'password'" 
                  id="contrasena"
                  class="w-full bg-[#061c1a]/90 border border-[#164e4b] text-[#e2e8f0] rounded-xl pl-10 pr-11 py-3 text-sm sm:text-base box-border transition-all focus:outline-none focus:border-[#3bf4c7] focus:ring-4 focus:ring-[#3bf4c7]/15 placeholder:text-[#64748b]" 
                  required 
                  placeholder="••••••••"
                />
                <button 
                  type="button"
                  @click="showPassword = !showPassword"
                  class="absolute inset-y-0 right-0 pr-3.5 flex items-center text-[#64748b] hover:text-[#3bf4c7] transition-colors bg-transparent border-none cursor-pointer"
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
              class="w-full bg-[#3bf4c7] border border-[#3bf4c7] text-[#051614] font-bold py-3 px-6 rounded-xl text-sm sm:text-base cursor-pointer transition-all duration-200 hover:bg-[#22d3a7] hover:shadow-[0_0_25px_rgba(59,244,199,0.45)] active:scale-[0.98] disabled:opacity-50 flex items-center justify-center gap-2 mt-2 shadow-lg"
            >
              <i v-if="authStore.loading" class="bi bi-arrow-repeat animate-spin text-lg"></i>
              <span v-if="authStore.loading">Autenticando...</span>
              <span v-else>Ingresar con Credenciales</span>
            </button>
          </form>

          <!-- Separador compacto -->
          <div class="flex items-center my-4">
            <div class="flex-grow border-t border-[#164e4b]"></div>
            <span class="px-3 text-[11px] text-[#64748b] uppercase tracking-widest font-semibold">o continuar con</span>
            <div class="flex-grow border-t border-[#164e4b]"></div>
          </div>

          <!-- Botón de Google Login Estilizado con Overlay Oficial -->
          <div class="relative w-full group">
            <!-- Diseño visual idéntico al botón principal -->
            <div class="w-full bg-[#061c1a]/90 border border-[#164e4b] text-white font-medium py-3 px-6 rounded-xl text-sm sm:text-base transition-all duration-200 group-hover:bg-[#164e4b]/40 group-hover:border-[#3bf4c7]/50 group-active:scale-[0.98] flex items-center justify-center gap-3 shadow-md">
              <i class="bi bi-google text-[#3bf4c7] text-lg group-hover:scale-110 transition-transform"></i>
              <span>Iniciar sesión con Google</span>
            </div>

            <!-- SDK Oficial de Google oculto por encima para capturar el evento de forma segura -->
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
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '../../stores/authStore';
import hospitalLogo from '../../assets/hospital-icon-animado-oscuro.svg';

const router = useRouter();
const authStore = useAuthStore();

const email = ref('');
const password = ref('');
const showPassword = ref(false);
const errorMessage = ref('');
const googleButtonRef = ref(null);

const mouseX = ref(0);
const mouseY = ref(0);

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
<template>
  <div class="fixed inset-0 w-full min-h-screen bg-[#051614] text-[#e2e8f0] flex items-center justify-center p-6 box-border font-sans">
    <main class="w-full max-w-[480px] bg-[#0d3330] border border-[#164e4b] rounded-2xl p-10 shadow-[0_15px_35px_rgba(0,0,0,0.6)] box-border">
      
      <header class="text-center mb-8">
        <h3 class="font-bold text-white text-3xl mb-1.5">Iniciar Sesión</h3>
        <p class="text-[#e2e8f0] text-sm opacity-80 m-0">Gestión de Servicio de Alimentación - Hospital</p>
      </header>

      <!-- Alerta de error -->
      <div v-if="authStore.error" class="mb-5">
        <div class="flex items-start p-3.5 rounded-lg mb-3 relative bg-[#3b0d0d] text-[#ffb3b3] border-l-4 border-[#dc3545] shadow-[0_4px_12px_rgba(0,0,0,0.2)]" role="alert">
          <div>
            <i class="bi bi-exclamation-triangle-fill text-xl mr-3 leading-none"></i>
          </div>
          <div class="flex-grow">
            <span class="block text-xs uppercase tracking-wider font-bold mb-0.5 opacity-90">Atención / Error</span>
            <p class="text-sm m-0 leading-normal">{{ authStore.error }}</p>
          </div>
          <button type="button" class="bg-transparent border-none text-inherit text-base cursor-pointer p-0 opacity-70 hover:opacity-100 transition-opacity ml-2" @click="authStore.error = null" aria-label="Cerrar">&times;</button>
        </div>
      </div>

      <!-- Formulario Tradicional -->
      <form @submit.prevent="handleLogin" class="space-y-6">
        <div>
          <label for="email" class="block text-xs font-bold text-white mb-2">Correo Electrónico</label>
          <input 
            v-model="email" 
            type="email" 
            id="email"
            class="w-full bg-[#061c1a] border border-[#164e4b] text-[#e2e8f0] rounded-lg px-4 py-3 text-base box-border transition-all focus:outline-none focus:border-[#3bf4c7] focus:ring-4 focus:ring-[#3bf4c7]/20 placeholder:text-[#64748b]" 
            required 
            placeholder="usuario@hospital.gov.ar"
          />
        </div>

        <div>
          <label for="contrasena" class="block text-xs font-bold text-white mb-2">Contraseña</label>
          <input 
            v-model="password" 
            type="password" 
            id="contrasena"
            class="w-full bg-[#061c1a] border border-[#164e4b] text-[#e2e8f0] rounded-lg px-4 py-3 text-base box-border transition-all focus:outline-none focus:border-[#3bf4c7] focus:ring-4 focus:ring-[#3bf4c7]/20 placeholder:text-[#64748b]" 
            required 
            placeholder="••••••••"
          />
        </div>

        <button 
          type="submit" 
          :disabled="authStore.loading"
          class="w-full bg-[#3bf4c7] border border-[#3bf4c7] text-[#051614] font-semibold py-3.5 rounded-lg text-base cursor-pointer transition-all hover:bg-[#22d3a7] active:scale-[0.99] disabled:opacity-50"
        >
          <span v-if="authStore.loading">Cargando...</span>
          <span v-else>Ingresar con Credenciales</span>
        </button>
      </form>

      <!-- Separador -->
      <div class="flex items-center my-6">
        <div class="flex-grow border-t border-[#164e4b]"></div>
        <span class="px-3 text-xs text-[#64748b] uppercase tracking-wider">o continuar con</span>
        <div class="flex-grow border-t border-[#164e4b]"></div>
      </div>

      <!-- Botón Google Login -->
      <button 
        @click="handleGoogleLogin"
        type="button"
        class="w-full bg-[#061c1a] border border-[#164e4b] text-white font-medium py-3.5 rounded-lg text-base cursor-pointer transition-all hover:bg-[#164e4b]/40 flex items-center justify-center gap-3"
      >
        <i class="bi bi-google text-[#3bf4c7] text-lg"></i>
        <span>Iniciar sesión con Google</span>
      </button>

    </main>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '../../stores/authStore';

const router = useRouter();
const authStore = useAuthStore();

const email = ref('');
const password = ref('');
const errorMessage = ref('');

// 1. Inicializar Google Identity Services cuando el componente se monta
onMounted(() => {
  if (window.google) {
    window.google.accounts.id.initialize({
      client_id: import.meta.env.VITE_GOOGLE_CLIENT_ID,
      callback: handleCredentialResponse
    });
  }
});

const handleLogin = async () => {
  try {
    errorMessage.value = '';
    const success = await authStore.login({
      email: email.value,
      password: password.value
    });

    if (success) {
      await router.push('/');     // Redirecciona a la página principal del portal
    }
  } catch (err) {
    errorMessage.value = typeof err === 'string' ? err : 'Credenciales inválidas';
  }
};

// Funcion para el boton de login con Google
const handleGoogleLogin = () => {
  if (window.google) {
    window.google.accounts.id.prompt((notification) => {
      if (notification.isNotDisplayed() || notification.isSkippedMoment()) {
        errorMessage.value = 'No se pudo abrir el inicio de sesión de Google. Verifique la configuración del navegador.';
      }
    });
  } else {
    errorMessage.value = 'El servicio de Google no está disponible en este momento.';
  }
};

const handleCredentialResponse = async (response) => {
  try {
    errorMessage.value = '';
    //se llama al metodo que comunica con el backend para autenticar al usuario con el token de Google
    const success = await authStore.loginWithGoogle(response.credential);

    if (success) {
      await router.push('/');
    }
  } catch (err) {
    errorMessage.value = typeof err === 'string' ? err : 'Error al autenticar con la cuenta de Google';
  }
};
</script>
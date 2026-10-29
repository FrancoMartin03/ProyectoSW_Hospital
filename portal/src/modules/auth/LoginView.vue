<template>
  <div class="fixed inset-0 w-full min-h-screen bg-[#051614] text-[#e2e8f0] flex items-center justify-center p-6 box-border font-sans">
    <main class="w-full max-w-[480px] bg-[#0d3330] border border-[#164e4b] rounded-2xl p-10 shadow-[0_15px_35px_rgba(0,0,0,0.6)] box-border">
      
      <header class="text-center mb-8">
        <h3 class="font-bold text-white text-3xl mb-1.5">Iniciar Sesión</h3>
        <p class="text-[#e2e8f0] text-sm opacity-80 m-0">Gestión de Servicio de Alimentación</p>
      </header>

      <!-- Alerta de error -->
      <div v-if="authStore.error" class="mb-5">
        <div class="flex items-start p-3.5 rounded-lg mb-3 relative bg-[#3b0d0d] text-[#ffb3b3] border-l-4 border-[#dc3545] shadow-[0_4px_12px_rgba(0,0,0,0.2)] animate-fade-in" role="alert">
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

      <form @submit.prevent="handleLogin">
        <div class="mb-6">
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

        <div class="mb-6">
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
          class="w-full bg-[#3bf4c7] border border-[#3bf4c7] text-[#051614] font-semibold py-3.5 rounded-lg text-base cursor-pointer transition-all hover:bg-[#22d3a7] active:scale-[0.99] mt-2 disabled:opacity-50"
        >
          <span v-if="authStore.loading">Cargando...</span>
          <span v-else>Ingresar</span>
        </button>
      </form>
    </main>
  </div>
</template>

<script setup>
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '../../stores/authStore';

const email = ref('');
const password = ref('');
const authStore = useAuthStore();
const router = useRouter();

const handleLogin = async () => {
  try {
    await authStore.login({
      email: email.value,
      password: password.value
    });

    // Redirección según el rol del usuario
    const role = authStore.userRole;
    if (role === 'Jefe de Servicio') {
      router.push('/requests');
    } else if (role === 'Servicio de Alimentación') {
      router.push('/authorizations');
    } else if (role === 'Sector Comedor') {
      router.push('/deliveries');
    } else {
      router.push('/');
    }
  } catch (err) {
    console.error('Fallo en el inicio de sesión:', err);
  }
};
</script>
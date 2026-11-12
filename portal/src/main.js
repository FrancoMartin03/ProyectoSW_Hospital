import { createApp } from 'vue';
import { createPinia } from 'pinia';
import router from './router'; 
import './style.css';
import App from './App.vue';
import api from './services/api'; 

const app = createApp(App);

app.use(createPinia());
app.use(router);

// Función para verificar el estado del servidor al cargar la app
const checkAppStatus = async () => {
  try {
    // Si el backend tiene MAINTENANCE_MODE = True, responderá con 503
    await api.get('/'); 
  } catch (error) {
    // Si el interceptor de api.js detecta 503, ya manejará la redirección a /maintenance
    console.warn("Verificación inicial de estado completada con error o mantenimiento.");
  } finally {
    // Montamos la aplicación Vue despues de la comprobacionquiero intergra
    app.mount('#app');
  }
};

checkAppStatus();
import { createRouter, createWebHistory } from 'vue-router';
import { useAuthStore } from '../stores/authStore';
import AppLayout from '../components/layout/AppLayout.vue';
import HomeView from '../components/layout/HomeView.vue';
import LoginView from '../modules/auth/LoginView.vue';
import PersonnelView from '../modules/personnel/PersonnelView.vue';
import ListDeliveries from '../modules/deliveries/ListDeliveriesView.vue';
import RegisterDeliveries from '../modules/deliveries/RegisterDeliveriesView.vue';
import DeliveriesSummary from '../modules/deliveries/DeliveriesSummaryView.vue';
import DeliveryDetailView from '../modules/deliveries/DeliveryDetailView.vue';
import MaintenanceView from '../modules/system/MaintenanceView.vue';

const routes = [
  {
    path: '/login',
    name: 'login',
    component: LoginView,
    meta: { title: 'Iniciar Sesión' }
  },
  {
    path: '/',
    component: AppLayout,
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'home',
        component: HomeView, 
        meta: { title: 'Tablero General' }
      },
      {
        path: 'personnel',
        name: 'personnel',
        component: PersonnelView,
        meta: { 
          title: 'Gestión de Personal',
          roles: ['Servicio de Alimentación', 'Jefe de Servicio'] 
        }
      },
      {
        path: 'deliveries',
        name: 'deliveries-list',
        component: ListDeliveries,
        meta: {
          title: 'Listado de Entregas',
          roles: ['Sector Comedor','Servicio de Alimentación'],
        }
      },
      {
        path: 'deliveries/:id',
        name: 'delivery-detail',
        component: DeliveryDetailView,
        meta: {
          title: 'Detalle de Entrega',
          roles: ['Sector Comedor','Servicio de Alimentación']
        }
      },
      {
        path: 'deliveries/register',
        name: 'deliveries-register',
        component: RegisterDeliveries,
        meta:{
          title: 'Registrar una nueva entrega',
          roles: ['Sector Comedor']
        }
      },
      {
        path: 'deliveries/summary',
        name: 'deliveries-summary',
        component: DeliveriesSummary,
        meta:{
          title: 'Resumen de entregas',
          roles: ['Servicio de Alimentación', 'Sector Comedor']
        }
      }
      // Resto de rutas
    ]
  },
  { //para el mantenimiento del frontend
    path: '/maintenance',
    name: 'maintenance',
    component: MaintenanceView,
    meta: { title: 'Sistema en Mantenimiento' }
  },
  // Redirección por defecto para rutas no encontradas (404)
  {
    path: '/:pathMatch(.*)*',
    redirect: '/'
  }
];

const router = createRouter({
  history: createWebHistory(),
  routes
});

router.beforeEach((to, from, next) => {
  const authStore = useAuthStore();
  
  // Cambiar el título de la pestaña del navegador dinámicamente
  document.title = `${to.meta.title || 'Gestión Hospital'} - Hospital`;

  // 1. Si la ruta requiere autenticación y el usuario NO está logueado
  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    return next({ name: 'login', query: { redirect: to.fullPath } });
  }

  // 2. Si el usuario ya está logueado e intenta ir al login, lo mandamos al inicio
  if (to.name === 'login' && authStore.isAuthenticated) {
    return next({ name: 'home' });
  }

  // 3. Si requiere un rol específico y el usuario no lo posee
  if (to.meta.roles && !to.meta.roles.includes(authStore.userRole)) {
    return next({ name: 'home' });
  }

  next();
});

export default router;
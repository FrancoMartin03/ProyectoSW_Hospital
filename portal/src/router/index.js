import { createRouter, createWebHistory } from 'vue-router';
import { useAuthStore } from '../stores/authStore';
import AppLayout from '../components/layout/AppLayout.vue';
import LoginView from '../modules/auth/LoginView.vue';

const routes = [
  {
    path: '/',
    redirect: '/login' 
  },
  {
    path: '/login',
    name: 'login',
    component: () => import('../modules/auth/LoginView.vue')
  },
  // Redirección para rutas no encontradas (404)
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

  // Si requiere autenticación y no hay token
  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    return next({ name: 'login' });
  }

  // Si la ruta requiere un rol específico y el usuario no lo tiene
  if (to.meta.roles && !to.meta.roles.includes(authStore.userRole)) {
    return next({ name: 'login' });
  }

  next();
});

export default router;
// src/composables/useUserMenu.js
import { ref, computed, onMounted, onUnmounted } from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '../stores/authStore';

export function useUserMenu() {
  const router = useRouter();
  const authStore = useAuthStore();

  const isUserDropdownOpen = ref(false);
  const isProfileModalOpen = ref(false);
  const dropdownRef = ref(null);

  // Estados computados del usuario
  const userName = computed(() => authStore.user?.nombreCompleto || 'Usuario');
  const userInitial = computed(() => userName.value.charAt(0).toUpperCase());
  const userRole = computed(() => authStore.userRole || 'Usuario');

  const userSector = computed(() => authStore.userSector || 'Sector desconocido');
  const userSectorId = computed(() => authStore.userSectorId ?? null);

  const openProfileModal = () => {
    isProfileModalOpen.value = true;
    isUserDropdownOpen.value = false;
  };

  const handleLogout = async () => {
    await authStore.logout();
    router.push({ name: 'login' });
  };

  // Lógica para cerrar al hacer clic afuera
  const handleClickOutside = (event) => {
    if (dropdownRef.value && !dropdownRef.value.contains(event.target)) {
      isUserDropdownOpen.value = false;
    }
  };

  onMounted(() => {
    document.addEventListener('click', handleClickOutside);
  });

  onUnmounted(() => {
    document.removeEventListener('click', handleClickOutside);
  });

  return {
    isUserDropdownOpen,
    isProfileModalOpen,
    dropdownRef,
    userName,
    userInitial,
    userRole,
    userSector,
    userSectorId,
    openProfileModal,
    handleLogout,
    authStore
  };
}
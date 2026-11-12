import { ref, computed } from 'vue';

const STORAGE_KEY = 'theme';

const readSavedTheme = () => {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (saved === 'light' || saved === 'dark') return saved;
  } catch {
    /* localStorage no disponible */
  }
  return 'dark';
};

const applyTheme = (value) => {
  document.documentElement.setAttribute('data-theme', value);
  try {
    localStorage.setItem(STORAGE_KEY, value);
  } catch {
    /* localStorage no disponible */
  }
};

const theme = ref(readSavedTheme());
applyTheme(theme.value); // se aplica apenas se importa, para evitar parpadeos

const setTheme = (next) => {
  const run = () => {
    theme.value = next;
    applyTheme(next);
  };
  const reduceMotion = window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
  if (document.startViewTransition && !reduceMotion) {
    document.startViewTransition(run);
  } else {
    run();
  }
};

export function useTheme() {
  const isDarkTheme = computed(() => theme.value === 'dark');
  const toggleTheme = () => setTheme(isDarkTheme.value ? 'light' : 'dark');
  return { theme, isDarkTheme, toggleTheme, setTheme };
}
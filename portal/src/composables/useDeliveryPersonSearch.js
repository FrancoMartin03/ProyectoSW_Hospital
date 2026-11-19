import { computed, onScopeDispose, ref, watch } from 'vue';
import { authorizedMealsService } from '../services/authorizedMealsService';

const searchDebounceDelay = 350;

/** Administra el estado y las acciones de búsqueda usadas en el registro de entregas. */
export function useDeliveryPersonSearch({ authStore, todayAsISODate, onApiConnected, onRequestError }) {
  const canSearchDni = computed(() => authStore.hasPermission('authmeals_index_detail'));
  const canSearchName = computed(() => authStore.hasPermission('authmeals_index'));
  const canSearchSector = computed(() => authStore.hasPermission('authmeals_index'));
  const searchMode = ref(canSearchDni.value ? 'dni' : 'name');
  const dniInput = ref('');
  const nameQuery = ref('');
  const selectedSectorId = ref('');
  const sectors = ref([]);
  const sectorsLoading = ref(false);
  const searching = ref(false);
  const searchPerformed = ref(false);
  const searchError = ref('');
  const searchPeople = ref([]);
  const hasMoreNameResults = ref(false);
  const nextNamePage = ref(2);
  const isValidDni = computed(() => /^[0-9]{7,8}$/.test(dniInput.value));

  let searchDebounceTimer;
  let searchRequestId = 0;
  let searchedNameQuery = '';

  // Espera a que termine la escritura e ignora respuestas de consultas anteriores.
  watch([searchMode, dniInput, nameQuery], ([mode, dni, name]) => {
    window.clearTimeout(searchDebounceTimer);
    const requestId = ++searchRequestId;
    const query = mode === 'dni' ? dni : name.trim();

    searching.value = false;
    searchPerformed.value = false;
    searchError.value = '';
    searchPeople.value = [];
    hasMoreNameResults.value = false;

    if (mode === 'dni' && canSearchDni.value && /^[0-9]{7,8}$/.test(query)) {
      searchPerformed.value = true;
      searching.value = true;
      searchDebounceTimer = window.setTimeout(() => searchByDni(requestId, query), searchDebounceDelay);
    } else if (mode === 'name' && canSearchName.value && query.length >= 2) {
      searchPerformed.value = true;
      searching.value = true;
      searchedNameQuery = query;
      nextNamePage.value = 2;
      searchDebounceTimer = window.setTimeout(() => fetchNameResults(1, false, requestId, query), searchDebounceDelay);
    }
  }, { flush: 'sync' });

  onScopeDispose(() => {
    window.clearTimeout(searchDebounceTimer);
    searchRequestId++;
  });

  /** Limpia busquedas y resultados*/
  function clearSearch(resetMode = false) {
    searchRequestId++;
    window.clearTimeout(searchDebounceTimer);
    searching.value = false;
    sectorsLoading.value = false;
    searchPerformed.value = false;
    searchError.value = '';
    searchPeople.value = [];
    hasMoreNameResults.value = false;
    nextNamePage.value = 2;
    searchedNameQuery = '';
    dniInput.value = '';
    nameQuery.value = '';
    selectedSectorId.value = '';
    if (resetMode) {
      searchMode.value = canSearchDni.value
        ? 'dni'
        : canSearchName.value
          ? 'name'
          : 'sector';
    }
  }

  /** Cambia el tipo de búsqueda si el usuario tiene el permiso correspondiente. */
  function setSearchMode(mode) {
    if (
      (mode === 'dni' && !canSearchDni.value) ||
      (mode === 'name' && !canSearchName.value) ||
      (mode === 'sector' && !canSearchSector.value)
    ) return;
    searchMode.value = mode;
    clearSearch();
    if (mode === 'sector') loadSectors();
  }

  /** Carga los sectores disponibles desde el endpoint de comidas autorizadas. */
  async function loadSectors() {
    if (!canSearchSector.value) return;

    const requestId = ++searchRequestId;
    sectorsLoading.value = true;
    searchError.value = '';
    sectors.value = [];

    try {
      const result = await authorizedMealsService.getAuthorizedMeals({
        fecha: todayAsISODate(),
        page: 1,
        per_page: 25
      });
      if (requestId !== searchRequestId) return;
      onApiConnected();
      sectors.value = result.sectores || [];
    } catch (error) {
      if (requestId === searchRequestId) {
        searchError.value = onRequestError(error, 'No se pudieron cargar los sectores.');
      }
    } finally {
      if (requestId === searchRequestId) sectorsLoading.value = false;
    }
  }

  watch(selectedSectorId, (sectorId) => {
    if (searchMode.value !== 'sector' || !sectorId || !canSearchSector.value) return;

    const requestId = ++searchRequestId;
    searchPerformed.value = true;
    searching.value = true;
    searchError.value = '';
    searchPeople.value = [];
    hasMoreNameResults.value = false;
    searchBySector(requestId, sectorId);
  }, { flush: 'sync' });

  /** Busca todas las solicitudes pendientes de un sector, leyendo cada página del endpoint. */
  async function searchBySector(requestId, sectorId) {
    const people = new Map();
    let page = 1;
    let totalPages = 1;

    try {
      do {
        const result = await authorizedMealsService.getAuthorizedMeals({
          fecha: todayAsISODate(),
          sector_id: sectorId,
          page,
          per_page: 25
        });
        if (requestId !== searchRequestId) return;
        onApiConnected();

        for (const meal of result.comidas || []) {
          if (meal.entregada) continue;

          const person = people.get(meal.dni) || {
            dni: meal.dni,
            nombre_completo: meal.nombre_apellido,
            meals: []
          };
          person.meals.push(meal);
          people.set(meal.dni, person);
        }

        totalPages = result.pagination?.pages || 1;
        page += 1;
      } while (page <= totalPages);

      if (requestId === searchRequestId) {
        searchPeople.value = [...people.values()]
          .map(person => normalizePersonMeals(person, person.meals));
      }
    } catch (error) {
      if (requestId === searchRequestId) {
        searchError.value = onRequestError(error, 'No se pudieron buscar las comidas pendientes del sector.');
      }
    } finally {
      if (requestId === searchRequestId) searching.value = false;
    }
  }

  /** Borra el DNI ingresado y el error asociado a la búsqueda. */
  function clearDni() {
    dniInput.value = '';
    searchError.value = '';
  }

  /** Limita la entrada manual del DNI a ocho caracteres numéricos. */
  function sanitizeDni(event) {
    dniInput.value = event.target.value.replace(/[^0-9]/g, '').slice(0, 8);
  }

  /** Agrega un dígito al DNI desde el teclado en pantalla. */
  function appendDniDigit(digit) {
    if (dniInput.value.length < 8) dniInput.value += digit;
  }

  /** Elimina el último dígito del DNI desde el teclado en pantalla. */
  function removeDniDigit() {
    dniInput.value = dniInput.value.slice(0, -1);
  }

  /** Estandariza los datos de persona y comidas recibidos desde los endpoints. */
  function normalizePersonMeals(person, meals) {
    return {
      dni: person.dni,
      name: person.nombre_completo || person.nombre_apellido || `DNI ${person.dni}`,
      meals: meals.map(meal => ({
        ...meal,
        tipo_menu: meal.tipo_menu || '—',
        entregada: Boolean(meal.entregada)
      }))
    };
  }

  /** Consulta las comidas autorizadas para un DNI y la fecha actual. */
  async function searchByDni(requestId, dni) {
    if (requestId !== searchRequestId) return;
    if (!authStore.hasPermission('authmeals_index_detail')) {
      searchError.value = 'No tenés permiso para consultar comidas autorizadas por persona.';
      searching.value = false;
      return;
    }

    try {
      const result = await authorizedMealsService.getByPerson(dni, { fecha: todayAsISODate() });
      if (requestId !== searchRequestId) return;
      onApiConnected();
      searchPeople.value = [normalizePersonMeals(result.persona, result.comidas || [])];
    } catch (error) {
      if (requestId === searchRequestId) {
        searchError.value = onRequestError(error, 'No se pudieron consultar las comidas autorizadas.');
      }
    } finally {
      if (requestId === searchRequestId) searching.value = false;
    }
  }

  /** Busca personas por nombre y agrega páginas posteriores cuando se solicita.*/
  async function fetchNameResults(page, append, requestId, query) {
    if (requestId !== searchRequestId) return;
    if (!authStore.hasPermission('authmeals_index')) {
      searchError.value = 'No tenés permiso para buscar comidas autorizadas por nombre.';
      searching.value = false;
      return;
    }

    searchError.value = '';
    searching.value = true;

    try {
      const result = await authorizedMealsService.getAuthorizedMeals({
        fecha: todayAsISODate(),
        nombre_apellido: query,
        page,
        per_page: 50
      });
      if (requestId !== searchRequestId) return;
      onApiConnected();

      const pagePeople = new Map();
      for (const meal of result.comidas || []) {
        const person = pagePeople.get(meal.dni) || {
          dni: meal.dni,
          nombre_completo: meal.nombre_apellido,
          meals: []
        };
        person.meals.push(meal);
        pagePeople.set(meal.dni, person);
      }
      const people = [...pagePeople.values()].map(person => normalizePersonMeals(person, person.meals));

      if (append) {
        const existing = new Map(searchPeople.value.map(person => [person.dni, person]));
        for (const person of people) {
          const current = existing.get(person.dni);
          if (current) current.meals.push(...person.meals);
          else existing.set(person.dni, person);
        }
        searchPeople.value = [...existing.values()];
      } else {
        searchPeople.value = people;
      }

      hasMoreNameResults.value = result.pagination?.current_page < result.pagination?.pages;
      nextNamePage.value = page + 1;
    } catch (error) {
      if (requestId === searchRequestId) {
        searchError.value = onRequestError(error, 'No se pudieron buscar personas por nombre.');
      }
    } finally {
      if (requestId === searchRequestId) searching.value = false;
    }
  }

  /** Solicita la siguiente página de resultados para el nombre buscado. */
  function loadMoreNameResults() {
    const requestId = ++searchRequestId;
    fetchNameResults(nextNamePage.value, true, requestId, searchedNameQuery);
  }

  /** Devuelve la comida del tipo solicitado para una persona, si existe. */
  function mealFor(person, mealType) {
    return person.meals.find(meal => meal.tipo_comida === mealType) || null;
  }

  return {
    canSearchDni,
    canSearchName,
    canSearchSector,
    searchMode,
    dniInput,
    nameQuery,
    selectedSectorId,
    sectors,
    sectorsLoading,
    searching,
    searchPerformed,
    searchError,
    searchPeople,
    hasMoreNameResults,
    isValidDni,
    clearSearch,
    setSearchMode,
    clearDni,
    sanitizeDni,
    appendDniDigit,
    removeDniDigit,
    loadMoreNameResults,
    mealFor
  };
}

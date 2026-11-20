import { computed, onScopeDispose, reactive, ref } from 'vue';
import { deliveryService } from '../services/deliveryService';

/** Administra el armado y la confirmación de un registro de entregas. */
export function useDeliveryRegistration({
  authStore,
  mealFor,
  clearSearch,
  clearSearchError,
  onApiConnected,
  onRequestError,
  onResetToSearch
}) {
  const registrationItems = ref([]);
  const addingMealKey = ref('');
  const feedback = ref(null);
  const confirmationOpen = ref(false);
  const confirmationError = ref('');
  const registering = ref(false);
  const responsibleMode = ref('included');
  const responsiblePersonId = ref('');
  const thirdParty = reactive({ dni: '', nombre: '', apellido: '' });
  const registrationPeople = computed(() => {
    const people = new Map();
    for (const item of registrationItems.value) {
      if (!people.has(item.person_id)) {
        people.set(item.person_id, { dni: item.person_id, name: item.name });
      }
    }
    return [...people.values()];
  });

  let returnToSearchTimer;

  onScopeDispose(() => {
    window.clearTimeout(returnToSearchTimer);
  });

  function mealKey(dni, mealType) {
    return `${dni}-${mealType}`;
  }

  function isMealQueued(dni, mealType) {
    return registrationItems.value.some(item => item.person_id === dni && item.tipo_comida === mealType);
  }

  function canAddMeal(person, mealType) {
    const meal = mealFor(person, mealType);
    return Boolean(meal && !meal.entregada && !isMealQueued(person.dni, mealType));
  }

  function addButtonLabel(person, mealType) {
    const meal = mealFor(person, mealType);
    if (isMealQueued(person.dni, mealType)) return 'Agregada';
    if (meal?.entregada) return 'Ya entregada';
    if (!meal) return 'No autorizada';
    return 'Agregar entrega';
  }

  async function addMealToRegistration(person, mealType) {
    if (!authStore.hasPermission('delivery_register_add')) return;
    if (!canAddMeal(person, mealType)) return;

    const key = mealKey(person.dni, mealType);
    addingMealKey.value = key;
    clearSearchError();
    feedback.value = null;
    try {
      const result = await deliveryService.addDeliveryToRegistration({
        dni: person.dni,
        tipo_comida: mealType
      });
      onApiConnected();
      registrationItems.value.push({
        person_id: result.person_id,
        tipo_comida: result.tipo_comida,
        tipo_menu: result.tipo_menu,
        name: person.name
      });
      feedback.value = { type: 'success', message: `${mealType} agregada para ${person.name}.` };
    } catch (error) {
      const message = onRequestError(error, 'No se pudo agregar la comida a la entrega.');
      feedback.value = { type: 'error', message };
    } finally {
      addingMealKey.value = '';
    }
  }

  function removeRegistrationItem(item) {
    registrationItems.value = registrationItems.value.filter(entry =>
      entry.person_id !== item.person_id || entry.tipo_comida !== item.tipo_comida
    );
    feedback.value = {
      type: 'success',
      message: `${item.tipo_comida} de ${item.name} se quitó de la entrega en curso.`
    };
  }

  function openConfirmation() {
    if (!authStore.hasPermission('delivery_register')) return;
    if (registrationItems.value.length === 0) return;
    responsibleMode.value = 'included';
    responsiblePersonId.value = registrationPeople.value[0]?.dni || '';
    confirmationError.value = '';
    confirmationOpen.value = true;
  }

  function closeConfirmation() {
    if (registering.value) return;
    confirmationOpen.value = false;
    confirmationError.value = '';
  }

  async function confirmRegistration() {
    if (!authStore.hasPermission('delivery_register')) return;
    registering.value = true;
    confirmationError.value = '';

    const payload = {
      personas: registrationItems.value.map(item => ({
        person_id: item.person_id,
        tipo_comida: item.tipo_comida
      }))
    };
    if (registrationPeople.value.length > 1) {
      payload.responsable = responsibleMode.value === 'included'
        ? { person_id: responsiblePersonId.value }
        : {
            dni: thirdParty.dni.trim(),
            nombre: thirdParty.nombre.trim(),
            apellido: thirdParty.apellido.trim()
          };
    }

    try {
      const result = await deliveryService.registerDeliveries(payload);
      onApiConnected();
      confirmationOpen.value = false;
      registrationItems.value = [];
      clearSearch();
      feedback.value = {
        type: 'success',
        message: result.message || 'Entrega registrada correctamente.'
      };
      window.clearTimeout(returnToSearchTimer);
      returnToSearchTimer = window.setTimeout(onResetToSearch, 4000);
    } catch (error) {
      confirmationError.value = onRequestError(error, 'No se pudo registrar la entrega.');
    } finally {
      registering.value = false;
    }
  }

  function resetRegistration() {
    window.clearTimeout(returnToSearchTimer);
    confirmationOpen.value = false;
    confirmationError.value = '';
    registrationItems.value = [];
    feedback.value = null;
    responsibleMode.value = 'included';
    responsiblePersonId.value = '';
    thirdParty.dni = '';
    thirdParty.nombre = '';
    thirdParty.apellido = '';
  }

  function clearFeedback() {
    feedback.value = null;
  }

  return {
    registrationItems,
    addingMealKey,
    feedback,
    confirmationOpen,
    confirmationError,
    registering,
    responsibleMode,
    responsiblePersonId,
    thirdParty,
    registrationPeople,
    mealKey,
    isMealQueued,
    canAddMeal,
    addButtonLabel,
    addMealToRegistration,
    removeRegistrationItem,
    openConfirmation,
    closeConfirmation,
    confirmRegistration,
    resetRegistration,
    clearFeedback
  };
}

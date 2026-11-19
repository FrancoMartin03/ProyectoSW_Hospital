<template>
  <Teleport to="body" :disabled="!kioskMode">
    <main
      class="registration-view min-h-screen text-hospital-text"
      :class="kioskMode
        ? 'fixed inset-0 z-[100] overflow-y-auto bg-hospital-primary'
        : 'mx-auto w-full max-w-7xl p-4 md:p-6'"
      @pointerdown="restartInactivityTimer"
      @keydown="restartInactivityTimer"
    >
      <div v-if="kioskMode" class="app-grid pointer-events-none absolute inset-0 z-0" aria-hidden="true"></div>
      <div :class="kioskMode ? 'relative z-10 mx-auto flex min-h-full w-full max-w-7xl flex-col px-4 py-4 md:px-8 md:py-6' : ''">
      <header class="mb-5 flex flex-wrap items-center justify-between gap-3">
        <div class="flex items-center gap-3">
          <div class="flex h-12 w-12 items-center justify-center rounded-2xl bg-hospital-accent text-2xl text-hospital-on-accent">
            <i class="bi bi-cup-hot-fill" aria-hidden="true"></i>
          </div>
          <div>
            <p class="m-0 text-xs font-semibold uppercase tracking-widest text-hospital-accent">Sector Comedor</p>
            <h1 class="m-0 text-xl font-bold text-hospital-strong md:text-2xl">Registro de entregas</h1>
          </div>
        </div>

        <div class="flex items-center gap-2">
          <div class="hidden text-right sm:block">
            <p class="m-0 text-sm font-semibold text-hospital-strong">{{ currentDate }}</p>
            <p class="m-0 text-xs text-hospital-muted">{{ currentTime }}</p>
          </div>
          <span
            v-if="apiConnected === false"
            class="rounded-full border border-red-500/50 bg-red-500/10 px-3 py-2 text-sm font-semibold text-red-300"
            role="status"
          >
            <i class="bi bi-wifi-off mr-1" aria-hidden="true"></i>
            Sin conexión
          </span>
          <button
            type="button"
            class="touch-target inline-flex items-center gap-2 rounded-xl border border-hospital-border bg-hospital-secondary px-3 text-sm font-semibold text-hospital-strong transition-colors hover:border-hospital-accent hover:bg-hospital-soft"
            :aria-pressed="kioskMode"
            @click="toggleKioskMode"
          >
            <i class="bi" :class="kioskMode ? 'bi-fullscreen-exit' : 'bi-fullscreen'" aria-hidden="true"></i>
            <span>{{ kioskMode ? 'Salir del modo kiosco' : 'Habilitar modo kiosco' }}</span>
          </button>
          <button
            type="button"
            class="touch-target inline-flex items-center justify-center rounded-xl border border-hospital-border bg-hospital-secondary px-4 text-hospital-strong hover:border-hospital-accent"
            aria-label="Abrir opciones de turno"
            title="Opciones de turno"
            @click="toggleTools"
          >
            <i class="bi bi-three-dots-vertical text-xl" aria-hidden="true"></i>
          </button>
        </div>
      </header>

      <div v-if="!canSearch" class="rounded-2xl border border-red-500/40 bg-red-950/30 p-5 text-red-200" role="alert">
        No tenés permiso para consultar comidas autorizadas.
      </div>

      <div v-else class="grid flex-1 grid-cols-1 items-start gap-5 lg:grid-cols-[minmax(0,1.15fr)_minmax(320px,0.85fr)]">
        <section class="space-y-5">
          <section class="rounded-2xl border border-hospital-border bg-hospital-secondary p-4 shadow-xl md:p-6" aria-labelledby="meal-selector-title">
            <div class="mb-3 flex flex-wrap items-center justify-between gap-2">
              <div>
                <h2 id="meal-selector-title" class="m-0 text-lg font-bold text-hospital-strong">Comida a entregar</h2>
                <p class="m-0 text-sm text-hospital-muted">
                  {{ mealSelectionManual ? 'Selección manual' : 'Sugerida según la hora local' }}
                </p>
              </div>
              <span class="rounded-full bg-hospital-soft px-3 py-2 text-sm font-semibold text-hospital-accent">
                {{ selectedMealType }}
              </span>
            </div>
            <div class="grid grid-cols-2 gap-2 sm:grid-cols-4">
              <button
                v-for="mealType in mealTypes"
                :key="mealType"
                type="button"
                class="touch-target rounded-xl border px-3 text-base font-semibold transition-colors"
                :class="selectedMealType === mealType
                  ? 'border-hospital-accent bg-hospital-accent text-hospital-on-accent'
                  : 'border-hospital-border bg-hospital-primary text-hospital-subtle hover:border-hospital-accent'"
                :aria-pressed="selectedMealType === mealType"
                @click="selectMealType(mealType)"
              >
                {{ mealType }}
              </button>
            </div>
          </section>

          <section class="rounded-2xl border border-hospital-border bg-hospital-secondary p-4 shadow-xl md:p-6" aria-labelledby="person-search-title">
            <div class="mb-4">
              <h2 id="person-search-title" class="m-0 text-lg font-bold text-hospital-strong">Buscar persona</h2>
              <p class="m-0 text-sm text-hospital-muted">Buscá por DNI o por nombre y apellido.</p>
            </div>

            <div class="mb-4 grid grid-cols-2 gap-2" role="group" aria-label="Tipo de búsqueda">
              <button
                v-if="canSearchDni"
                type="button"
                class="touch-target rounded-xl border text-base font-semibold transition-colors"
                :class="searchMode === 'dni' ? 'border-hospital-accent bg-hospital-accent text-hospital-on-accent' : 'border-hospital-border bg-hospital-primary text-hospital-subtle hover:border-hospital-accent'"
                :aria-pressed="searchMode === 'dni'"
                @click="setSearchMode('dni')"
              >
                <i class="bi bi-123 mr-2" aria-hidden="true"></i>DNI
              </button>
              <button
                v-if="canSearchName"
                type="button"
                class="touch-target rounded-xl border text-base font-semibold transition-colors"
                :class="searchMode === 'name' ? 'border-hospital-accent bg-hospital-accent text-hospital-on-accent' : 'border-hospital-border bg-hospital-primary text-hospital-subtle hover:border-hospital-accent'"
                :aria-pressed="searchMode === 'name'"
                @click="setSearchMode('name')"
              >
                <i class="bi bi-person mr-2" aria-hidden="true"></i>Nombre
              </button>
            </div>

            <form v-if="searchMode === 'dni'" class="space-y-3" @submit.prevent="searchByDni">
              <label for="person-dni" class="block text-sm font-semibold text-hospital-subtle">DNI (7 u 8 dígitos)</label>
              <input
                id="person-dni"
                v-model="dniInput"
                type="text"
                :inputmode="kioskMode ? 'none' : 'numeric'"
                autocomplete="off"
                :readonly="kioskMode"
                maxlength="8"
                placeholder="Ej.: 32123456"
                class="min-h-16 w-full rounded-xl border border-hospital-border bg-hospital-primary px-4 text-lg font-normal tracking-normal text-hospital-strong placeholder:text-hospital-subtle/75 focus:border-hospital-accent focus:outline-none"
                :aria-describedby="kioskMode ? 'dni-help' : undefined"
                @input="sanitizeDni"
              >
              <p v-if="kioskMode" id="dni-help" class="sr-only">Usá el teclado numérico en pantalla.</p>

              <div v-if="kioskMode" class="grid grid-cols-4 gap-2" aria-label="Teclado numérico">
                <button
                  v-for="digit in keypadDigits"
                  :key="digit"
                  type="button"
                  class="touch-target rounded-xl border border-hospital-border bg-hospital-primary text-xl font-bold text-hospital-strong hover:border-hospital-accent active:bg-hospital-soft"
                  :aria-label="`Ingresar ${digit}`"
                  @click="appendDniDigit(digit)"
                >
                  {{ digit }}
                </button>
                <button
                  type="button"
                  class="touch-target rounded-xl border border-hospital-border bg-hospital-primary text-lg font-semibold text-hospital-subtle hover:border-hospital-accent"
                  aria-label="Borrar último dígito"
                  @click="removeDniDigit"
                >
                  <i class="bi bi-backspace" aria-hidden="true"></i>
                </button>
                <button
                  type="button"
                  class="touch-target col-span-2 rounded-xl border border-hospital-border bg-hospital-primary text-base font-semibold text-hospital-subtle hover:border-hospital-accent"
                  @click="clearDni"
                >
                  Limpiar
                </button>
              </div>
              <button
                type="submit"
                class="touch-target w-full rounded-xl bg-hospital-accent text-lg font-bold text-hospital-on-accent hover:bg-hospital-accent-hover disabled:cursor-not-allowed disabled:opacity-50"
                :disabled="searching || !isValidDni"
              >
                <i class="bi bi-search mr-2" aria-hidden="true"></i>
                {{ searching ? 'Buscando…' : 'Buscar persona' }}
              </button>
            </form>

            <form v-else class="space-y-3" @submit.prevent="searchByName">
              <label for="person-name" class="block text-sm font-semibold text-hospital-subtle">Nombre o apellido</label>
              <input
                id="person-name"
                v-model="nameQuery"
                type="search"
                autocomplete="off"
                placeholder="Ej.: María Solís"
                class="touch-target w-full rounded-xl border border-hospital-border bg-hospital-primary px-4 text-lg text-hospital-strong placeholder:text-hospital-muted focus:border-hospital-accent focus:outline-none"
              >
              <button
                type="submit"
                class="touch-target w-full rounded-xl bg-hospital-accent text-lg font-bold text-hospital-on-accent hover:bg-hospital-accent-hover disabled:cursor-not-allowed disabled:opacity-50"
                :disabled="searching || nameQuery.trim().length < 2"
              >
                <i class="bi bi-search mr-2" aria-hidden="true"></i>
                {{ searching ? 'Buscando…' : 'Buscar personas' }}
              </button>
            </form>

            <div v-if="searchError" class="mt-4 rounded-xl border border-red-500/40 bg-red-950/30 p-3 text-sm text-red-200" role="alert">
              {{ searchError }}
            </div>
          </section>

          <section v-if="searchPerformed" class="space-y-3" aria-live="polite">
            <div v-if="searchPeople.length === 0 && !searching" class="rounded-2xl border border-hospital-border bg-hospital-secondary p-5 text-center text-hospital-muted">
              No se encontraron personas o comidas autorizadas para hoy.
            </div>

            <article
              v-for="person in searchPeople"
              :key="person.dni"
              class="rounded-2xl border border-hospital-border bg-hospital-secondary p-4 shadow-lg md:p-5"
            >
              <div class="mb-4 flex flex-wrap items-start justify-between gap-2 border-b border-hospital-border/70 pb-3">
                <div>
                  <h3 class="m-0 text-xl font-bold text-hospital-strong">{{ person.name }}</h3>
                  <p class="m-0 font-mono text-base text-hospital-subtle">DNI {{ person.dni }}</p>
                </div>
                <span class="rounded-full border border-hospital-border bg-hospital-primary px-3 py-2 text-sm text-hospital-subtle">
                  {{ selectedMealType }}
                </span>
              </div>

              <div class="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                <div class="min-w-0">
                  <template v-if="mealFor(person, selectedMealType)">
                    <p class="m-0 text-lg font-bold text-hospital-strong">
                      {{ selectedMealType }} · Menú {{ mealFor(person, selectedMealType).tipo_menu }}
                    </p>
                    <p
                      class="m-0 mt-1 flex items-center gap-2 text-base font-semibold"
                      :class="mealFor(person, selectedMealType).entregada ? 'text-emerald-400' : 'text-amber-300'"
                    >
                      <i
                        class="bi"
                        :class="mealFor(person, selectedMealType).entregada ? 'bi-check-circle-fill' : 'bi-hourglass-split'"
                        aria-hidden="true"
                      ></i>
                      {{ mealFor(person, selectedMealType).entregada ? 'Entregada' : 'Autorizada pendiente' }}
                    </p>
                  </template>
                  <p v-else class="m-0 flex items-center gap-2 text-base font-semibold text-red-300">
                    <i class="bi bi-x-circle-fill" aria-hidden="true"></i>
                    No autorizada para {{ selectedMealType }}
                  </p>
                </div>

                <button
                  v-if="authStore.hasPermission('delivery_register_add')"
                  type="button"
                  class="touch-target shrink-0 rounded-xl bg-hospital-accent px-5 text-base font-bold text-hospital-on-accent hover:bg-hospital-accent-hover disabled:cursor-not-allowed disabled:opacity-50"
                  :disabled="!canAddMeal(person, selectedMealType) || addingMealKey === mealKey(person.dni, selectedMealType)"
                  @click="addMealToRegistration(person, selectedMealType)"
                >
                  <i class="bi mr-2" :class="isMealQueued(person.dni, selectedMealType) ? 'bi-check2' : 'bi-plus-lg'" aria-hidden="true"></i>
                  {{ addButtonLabel(person, selectedMealType) }}
                </button>
              </div>
            </article>

            <button
              v-if="hasMoreNameResults"
              type="button"
              class="touch-target w-full rounded-xl border border-hospital-border bg-hospital-secondary text-base font-semibold text-hospital-subtle hover:border-hospital-accent"
              :disabled="searching"
              @click="loadMoreNameResults"
            >
              {{ searching ? 'Cargando…' : 'Ver más resultados' }}
            </button>
          </section>
        </section>

        <aside class="space-y-5 lg:sticky lg:top-5">
          <section class="rounded-2xl border border-hospital-border bg-hospital-secondary p-4 shadow-xl md:p-5" aria-labelledby="registration-title">
            <div class="mb-4 flex items-center justify-between gap-3">
              <div>
                <h2 id="registration-title" class="m-0 text-lg font-bold text-hospital-strong">Entrega en curso</h2>
                <p class="m-0 text-sm text-hospital-muted">{{ registrationItems.length }} comida(s) agregada(s)</p>
              </div>
              <span class="flex h-11 min-w-11 items-center justify-center rounded-full bg-hospital-soft px-3 text-lg font-bold text-hospital-accent">
                {{ registrationItems.length }}
              </span>
            </div>

            <div v-if="registrationItems.length === 0" class="rounded-xl border border-dashed border-hospital-border p-5 text-center text-sm text-hospital-muted">
              Buscá una persona y agregá una comida autorizada.
            </div>

            <ul v-else class="m-0 max-h-80 list-none space-y-2 overflow-y-auto p-0">
              <li
                v-for="item in registrationItems"
                :key="mealKey(item.person_id, item.tipo_comida)"
                class="flex items-center justify-between gap-3 rounded-xl border border-hospital-border bg-hospital-primary p-3"
              >
                <div class="min-w-0">
                  <p class="m-0 truncate font-semibold text-hospital-strong">{{ item.name }}</p>
                  <p class="m-0 text-sm text-hospital-subtle">DNI {{ item.person_id }} · {{ item.tipo_comida }}</p>
                  <p class="m-0 text-xs text-hospital-muted">Menú {{ item.tipo_menu }}</p>
                </div>
                <button
                  type="button"
                  class="touch-target shrink-0 rounded-lg border border-hospital-border px-3 text-red-300 hover:border-red-400"
                  :aria-label="`Quitar ${item.tipo_comida} de ${item.name}`"
                  @click="removeRegistrationItem(item)"
                >
                  <i class="bi bi-trash3" aria-hidden="true"></i>
                </button>
              </li>
            </ul>

            <button
              v-if="registrationItems.length > 0"
              type="button"
              class="touch-target mt-4 w-full rounded-xl bg-hospital-accent text-lg font-bold text-hospital-on-accent hover:bg-hospital-accent-hover disabled:cursor-not-allowed disabled:opacity-50"
              :disabled="!authStore.hasPermission('delivery_register')"
              @click="openConfirmation"
            >
              <i class="bi bi-check2-circle mr-2" aria-hidden="true"></i>
              Revisar y confirmar
            </button>
            <p v-if="registrationItems.length > 0 && !authStore.hasPermission('delivery_register')" class="mb-0 mt-2 text-sm text-red-300">
              No tenés permiso para confirmar entregas.
            </p>
          </section>

          <div v-if="feedback" class="rounded-2xl border p-4 text-base font-semibold" :class="feedback.type === 'success' ? 'border-emerald-500/40 bg-emerald-950/30 text-emerald-200' : 'border-red-500/40 bg-red-950/30 text-red-200'" role="status">
            <i class="bi mr-2" :class="feedback.type === 'success' ? 'bi-check-circle-fill' : 'bi-exclamation-triangle-fill'" aria-hidden="true"></i>
            {{ feedback.message }}
          </div>
        </aside>
      </div>
    </div>

    <Teleport to="body">
      <div v-if="toolsOpen" class="fixed inset-0 z-[120] flex items-center justify-center overflow-y-auto bg-black/70 p-3 sm:p-5" @click.self="closeTools">
      <section class="max-h-[calc(100dvh-1.5rem)] w-full max-w-2xl overflow-y-auto rounded-2xl border border-hospital-border bg-hospital-secondary p-5 shadow-2xl sm:max-h-[calc(100dvh-2.5rem)] md:p-6" role="dialog" aria-modal="true" aria-labelledby="tools-title">
        <div class="mb-4 flex items-center justify-between gap-3">
          <div>
            <h2 id="tools-title" class="m-0 text-xl font-bold text-hospital-strong">Opciones del turno</h2>
            <p class="m-0 text-sm text-hospital-muted">Seleccioná lo que desees visualizar del turno de hoy</p>
          </div>
          <button type="button" class="touch-target w-9 h-9 rounded-xl bg-hospital-primary border border-hospital-border text-hospital-muted hover:text-hospital-strong hover:border-hospital-accent transition-all flex items-center justify-center cursor-pointer" aria-label="Cerrar opciones" @click="closeTools">
            <i class="bi bi-x-lg"></i>
          </button>
        </div>

        <div class="mb-4 grid grid-cols-2 gap-2">
          <button
            v-if="authStore.hasPermission('delivery_summary')"
            type="button"
            class="touch-target rounded-xl border text-base font-semibold transition-colors cursor-pointer"
            :class="activeTool === 'summary' ? 'border-hospital-accent bg-hospital-accent text-hospital-on-accent' : 'border-hospital-border bg-hospital-primary text-hospital-subtle hover:border-hospital-accent'"
            @click="openSummary"
          >
            Resumen del día
          </button>
          <button
            v-if="authStore.hasPermission('delivery_index')"
            type="button"
            class="touch-target rounded-xl border text-base font-semibold transition-colors cursor-pointer"
            :class="activeTool === 'recent' ? 'border-hospital-accent bg-hospital-accent text-hospital-on-accent' : 'border-hospital-border bg-hospital-primary text-hospital-subtle hover:border-hospital-accent'"
            @click="openRecentDeliveries"
          >
            Entregas recientes
          </button>
        </div>

        <div v-if="activeTool === 'summary'">
          <p v-if="toolsLoading" class="py-6 text-center text-hospital-muted" role="status">Cargando resumen…</p>
          <p v-else-if="toolsError" class="rounded-xl bg-red-950/30 p-3 text-red-200" role="alert">{{ toolsError }}</p>
          <template v-else>
            <div class="mb-4 grid grid-cols-2 gap-3">
              <div class="rounded-xl border border-hospital-border bg-hospital-primary p-4">
                <p class="m-0 text-sm text-hospital-muted">Autorizadas hoy</p>
                <p class="m-0 text-3xl font-bold text-hospital-accent">{{ summaryTotals.authorized }}</p>
              </div>
              <div class="rounded-xl border border-hospital-border bg-hospital-primary p-4">
                <p class="m-0 text-sm text-hospital-muted">Entregadas hoy</p>
                <p class="m-0 text-3xl font-bold text-hospital-accent">{{ summaryTotals.delivered }}</p>
              </div>
            </div>
            <div class="space-y-2">
              <div v-for="row in daySummary" :key="`${row.tipo_comida}-${row.tipo_menu}`" class="flex items-center justify-between gap-3 rounded-xl border border-hospital-border bg-hospital-primary p-3">
                <div>
                  <p class="m-0 font-semibold text-hospital-strong">{{ row.tipo_comida }} · {{ row.tipo_menu }}</p>
                  <p class="m-0 text-sm text-hospital-muted">{{ row.total_entregados }} de {{ row.total_autorizados }} entregadas</p>
                </div>
                <span class="text-xl font-bold text-hospital-accent">{{ row.total_entregados }}</span>
              </div>
              <p v-if="daySummary.length === 0" class="rounded-xl border border-hospital-border p-4 text-center text-hospital-muted">
                No hay comidas autorizadas para hoy.
              </p>
            </div>
          </template>
        </div>

        <div v-if="activeTool === 'recent'">
          <p v-if="toolsLoading" class="py-6 text-center text-hospital-muted" role="status">Cargando entregas…</p>
          <p v-else-if="toolsError" class="rounded-xl bg-red-950/30 p-3 text-red-200" role="alert">{{ toolsError }}</p>
          <ul v-else-if="recentDeliveries.length" class="m-0 list-none space-y-2 p-0">
            <li v-for="delivery in recentDeliveries" :key="delivery.entrega_id" class="flex items-center justify-between gap-3 rounded-xl border border-hospital-border bg-hospital-primary p-3">
              <div>
                <p class="m-0 font-semibold text-hospital-strong">{{ delivery.tipo_comida || 'Comida' }} · Entrega #{{ delivery.entrega_id }}</p>
                <p class="m-0 text-sm text-hospital-muted">Responsable DNI: {{ delivery.responsable_dni || '—' }}</p>
              </div>
              <i class="bi bi-check-circle-fill text-xl text-emerald-400" aria-label="Registrada"></i>
            </li>
          </ul>
          <p v-else class="rounded-xl border border-hospital-border p-4 text-center text-hospital-muted">
            Todavía no hay entregas registradas hoy.
          </p>
        </div>
        <div class="mt-5 flex flex-wrap justify-between gap-2 border-t border-hospital-border pt-4">
          <button type="button" class="touch-target ml-auto rounded-xl border border-red-500/50 px-4 font-semibold text-red-300 hover:bg-red-950/30 cursor-pointer" @click="authStore.logout()">
            <i class="bi bi-box-arrow-right mr-2" aria-hidden="true"></i>Cerrar sesión
          </button>
        </div>
      </section>
      </div>
    </Teleport>

    <Teleport to="body">
      <div v-if="confirmationOpen" class="fixed inset-0 z-[130] flex items-center justify-center overflow-y-auto bg-black/75 p-3 sm:p-5" @click.self="closeConfirmation">
      <section class="max-h-[calc(100dvh-1.5rem)] w-full max-w-xl overflow-y-auto rounded-2xl border border-hospital-border bg-hospital-secondary p-5 shadow-2xl sm:max-h-[calc(100dvh-2.5rem)] md:p-6" role="dialog" aria-modal="true" aria-labelledby="confirm-title">
        <h2 id="confirm-title" class="m-0 text-xl font-bold text-hospital-strong">Confirmar entrega</h2>
        <p class="mb-4 mt-1 text-sm text-hospital-muted">Revisá las personas, comidas y menú antes de registrar.</p>

        <ul class="mb-5 m-0 list-none space-y-2 p-0">
          <li v-for="item in registrationItems" :key="mealKey(item.person_id, item.tipo_comida)" class="rounded-xl border border-hospital-border bg-hospital-primary p-3">
            <p class="m-0 font-semibold text-hospital-strong">{{ item.name }} · DNI {{ item.person_id }}</p>
            <p class="m-0 text-sm text-hospital-subtle">{{ item.tipo_comida }} · Menú {{ item.tipo_menu }}</p>
          </li>
        </ul>

        <div v-if="registrationPeople.length > 1" class="space-y-4">
          <fieldset class="m-0 space-y-2 border-0 p-0">
            <legend class="mb-2 text-base font-bold text-hospital-strong">Responsable del retiro</legend>
            <label class="flex min-h-12 cursor-pointer items-center gap-3 rounded-xl border border-hospital-border bg-hospital-primary p-3 text-hospital-subtle">
              <input v-model="responsibleMode" type="radio" value="included">
              Una de las personas incluidas
            </label>
            <label class="flex min-h-12 cursor-pointer items-center gap-3 rounded-xl border border-hospital-border bg-hospital-primary p-3 text-hospital-subtle">
              <input v-model="responsibleMode" type="radio" value="third">
              Un tercero no registrado
            </label>
          </fieldset>

          <div v-if="responsibleMode === 'included'" class="space-y-2">
            <label for="responsible-person" class="block text-sm font-semibold text-hospital-subtle">Persona responsable</label>
            <select id="responsible-person" v-model="responsiblePersonId" class="touch-target w-full rounded-xl border border-hospital-border bg-hospital-primary px-3 text-base text-hospital-strong">
              <option v-for="person in registrationPeople" :key="person.dni" :value="person.dni">
                {{ person.name }} · DNI {{ person.dni }}
              </option>
            </select>
          </div>

          <div v-else class="grid grid-cols-1 gap-3 sm:grid-cols-3">
            <label class="text-sm font-semibold text-hospital-subtle sm:col-span-1">
              DNI
              <input v-model="thirdParty.dni" type="text" inputmode="numeric" maxlength="8" autocomplete="off" class="touch-target mt-1 w-full rounded-xl border border-hospital-border bg-hospital-primary px-3 text-base text-hospital-strong">
            </label>
            <label class="text-sm font-semibold text-hospital-subtle">
              Nombre
              <input v-model="thirdParty.nombre" type="text" maxlength="100" autocomplete="off" class="touch-target mt-1 w-full rounded-xl border border-hospital-border bg-hospital-primary px-3 text-base text-hospital-strong">
            </label>
            <label class="text-sm font-semibold text-hospital-subtle">
              Apellido
              <input v-model="thirdParty.apellido" type="text" maxlength="100" autocomplete="off" class="touch-target mt-1 w-full rounded-xl border border-hospital-border bg-hospital-primary px-3 text-base text-hospital-strong">
            </label>
          </div>
          <p class="m-0 rounded-xl border border-hospital-border bg-hospital-primary p-3 text-sm text-hospital-subtle">
            <span class="font-semibold text-hospital-strong">Responsable seleccionado: </span>
            <template v-if="responsibleMode === 'included'">
              {{ registrationPeople.find(person => person.dni === responsiblePersonId)?.name || 'Seleccioná una persona' }}
              <span v-if="responsiblePersonId"> · DNI {{ responsiblePersonId }}</span>
            </template>
            <template v-else>
              {{ [thirdParty.nombre, thirdParty.apellido].filter(Boolean).join(' ') || 'Tercero' }}
              <span v-if="thirdParty.dni"> · DNI {{ thirdParty.dni }}</span>
            </template>
          </p>
        </div>

        <p v-if="confirmationError" class="mt-4 rounded-xl border border-red-500/40 bg-red-950/30 p-3 text-sm text-red-200" role="alert">
          {{ confirmationError }}
        </p>

        <div class="mt-5 flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
          <button type="button" class="touch-target rounded-xl border border-hospital-border px-5 font-semibold text-hospital-subtle" :disabled="registering" @click="closeConfirmation">
            Volver
          </button>
          <button
            type="button"
            class="touch-target rounded-xl bg-hospital-accent px-5 font-bold text-hospital-on-accent hover:bg-hospital-accent-hover disabled:cursor-not-allowed disabled:opacity-50"
            :disabled="registering || !authStore.hasPermission('delivery_register')"
            @click="confirmRegistration"
          >
            <i class="bi bi-check2-circle mr-2" aria-hidden="true"></i>
            {{ registering ? 'Registrando…' : 'Confirmar entrega' }}
          </button>
        </div>
      </section>
      </div>
    </Teleport>
    </main>
  </Teleport>
</template>

<script setup>
import { computed, onMounted, onUnmounted, reactive, ref } from 'vue';
import { deliveryService } from '../../services/deliveryService';
import { authorizedMealsService } from '../../services/authorizedMealsService';
import { useAuthStore } from '../../stores/authStore';
import { useConfigStore } from '../../stores/configStore';

const authStore = useAuthStore();
const mealTypes = ['Desayuno', 'Almuerzo', 'Merienda', 'Cena'];
const keypadDigits = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '0'];
const kioskMode = ref(false);
const now = ref(new Date());
const canSearchDni = computed(() => authStore.hasPermission('authmeals_index_detail'));
const canSearchName = computed(() => authStore.hasPermission('authmeals_index'));
const searchMode = ref(canSearchDni.value ? 'dni' : 'name');
const dniInput = ref('');
const nameQuery = ref('');
const searching = ref(false);
const searchPerformed = ref(false);
const searchError = ref('');
const searchPeople = ref([]);
const hasMoreNameResults = ref(false);
const nextNamePage = ref(2);
const selectedMealType = ref(suggestedMealForHour(now.value.getHours(), now.value.getMinutes()));
const mealSelectionManual = ref(false);
const registrationItems = ref([]);
const addingMealKey = ref('');
const feedback = ref(null);
const apiConnected = ref(null);
const confirmationOpen = ref(false);
const confirmationError = ref('');
const registering = ref(false);
const responsibleMode = ref('included');
const responsiblePersonId = ref('');
const thirdParty = reactive({ dni: '', nombre: '', apellido: '' });
const toolsOpen = ref(false);
const activeTool = ref('');
const toolsLoading = ref(false);
const toolsError = ref('');
const daySummary = ref([]);
const recentDeliveries = ref([]);
const inactivityTimeout = 60_000;
let inactivityTimer;
let returnToSearchTimer;
let clockTimer;

const isValidDni = computed(() => /^[0-9]{7,8}$/.test(dniInput.value));
const currentDate = computed(() => now.value.toLocaleDateString('es-AR', {
  weekday: 'long',
  day: '2-digit',
  month: '2-digit',
  year: 'numeric'
}));
const currentTime = computed(() => now.value.toLocaleTimeString('es-AR', {
  hour: '2-digit',
  minute: '2-digit'
}));
const canSearch = computed(() => canSearchDni.value || canSearchName.value);
const registrationPeople = computed(() => {
  const people = new Map();
  for (const item of registrationItems.value) {
    if (!people.has(item.person_id)) {
      people.set(item.person_id, { dni: item.person_id, name: item.name });
    }
  }
  return [...people.values()];
});
const summaryTotals = computed(() => daySummary.value.reduce((totals, row) => ({
  authorized: totals.authorized + Number(row.total_autorizados || 0),
  delivered: totals.delivered + Number(row.total_entregados || 0)
}), { authorized: 0, delivered: 0 }));

// Meal schedules come from /api/configuration; if "hasta" < "desde", the meal crosses midnight
function suggestedMealForHour(hour, minute = 0) {
  const toMinutes = (hhmm) => {
    const [h, m] = hhmm.split(':').map(Number);
    return h * 60 + m;
  };
  const minutes = hour * 60 + minute;
  const meals = { desayuno: 'Desayuno', almuerzo: 'Almuerzo', merienda: 'Merienda', cena: 'Cena' };
  const schedules = useConfigStore().horariosComidas;
  let nextMeal = 'Cena';
  let nextWait = Infinity;
  for (const [key, meal] of Object.entries(meals)) {
    if (!schedules[key]) continue;
    const from = toMinutes(schedules[key].desde);
    const to = toMinutes(schedules[key].hasta);
    const inProgress = from < to
      ? minutes >= from && minutes < to
      : minutes >= from || minutes < to;
    if (inProgress) return meal;
    // Minutes until this meal starts, wrapping past midnight
    const wait = (from - minutes + 24 * 60) % (24 * 60);
    if (wait < nextWait) {
      nextMeal = meal;
      nextWait = wait;
    }
  }
  // The time falls in a gap between meals: suggest the next one to start
  return nextMeal;
}

function todayAsISODate() {
  const date = new Date();
  const localDate = new Date(date.getTime() - date.getTimezoneOffset() * 60000);
  return localDate.toISOString().slice(0, 10);
}

function restartInactivityTimer() {
  feedback.value = null;
  window.clearTimeout(inactivityTimer);
  inactivityTimer = window.setTimeout(resetToSearch, inactivityTimeout);
}

function resetToSearch() {
  clearTimeout(returnToSearchTimer);
  confirmationOpen.value = false;
  confirmationError.value = '';
  registrationItems.value = [];
  searchPeople.value = [];
  searchPerformed.value = false;
  searchError.value = '';
  dniInput.value = '';
  nameQuery.value = '';
  searchMode.value = 'dni';
  selectedMealType.value = suggestedMealForHour(now.value.getHours(), now.value.getMinutes());
  mealSelectionManual.value = false;
  feedback.value = null;
  thirdParty.dni = '';
  thirdParty.nombre = '';
  thirdParty.apellido = '';
  restartInactivityTimer();
}

function setSearchMode(mode) {
  if ((mode === 'dni' && !canSearchDni.value) || (mode === 'name' && !canSearchName.value)) return;
  searchMode.value = mode;
  searchError.value = '';
  searchPeople.value = [];
  searchPerformed.value = false;
  dniInput.value = '';
  nameQuery.value = '';
}

function selectMealType(mealType) {
  selectedMealType.value = mealType;
  mealSelectionManual.value = true;
}

function appendDniDigit(digit) {
  if (dniInput.value.length < 8) dniInput.value += digit;
}

function removeDniDigit() {
  dniInput.value = dniInput.value.slice(0, -1);
}

function clearDni() {
  dniInput.value = '';
  searchError.value = '';
}

function sanitizeDni(event) {
  dniInput.value = event.target.value.replace(/[^0-9]/g, '').slice(0, 8);
}

function markApiConnected() {
  apiConnected.value = true;
}

function handleRequestError(error, fallback) {
  if (!error.response) apiConnected.value = false;
  else apiConnected.value = true;
  return error.response?.data?.error || fallback;
}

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

async function searchByDni() {
  if (!authStore.hasPermission('authmeals_index_detail')) {
    searchError.value = 'No tenés permiso para consultar comidas autorizadas por persona.';
    return;
  }
  if (!isValidDni.value) {
    searchError.value = 'Ingresá un DNI válido de 7 u 8 dígitos.';
    return;
  }

  searching.value = true;
  searchError.value = '';
  searchPeople.value = [];
  searchPerformed.value = true;
  try {
    const result = await authorizedMealsService.getByPerson(dniInput.value, { fecha: todayAsISODate() });
    markApiConnected();
    searchPeople.value = [normalizePersonMeals(result.persona, result.comidas || [])];
  } catch (error) {
    searchError.value = handleRequestError(error, 'No se pudieron consultar las comidas autorizadas.');
  } finally {
    searching.value = false;
  }
}

async function fetchNameResults(page, append) {
  if (!authStore.hasPermission('authmeals_index')) {
    searchError.value = 'No tenés permiso para buscar comidas autorizadas por nombre.';
    return;
  }

  searching.value = true;
  searchError.value = '';
  if (!append) {
    searchPeople.value = [];
    searchPerformed.value = true;
  }

  try {
    const result = await authorizedMealsService.getAuthorizedMeals({
      fecha: todayAsISODate(),
      nombre_apellido: nameQuery.value.trim(),
      page,
      per_page: 50
    });
    markApiConnected();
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
    searchError.value = handleRequestError(error, 'No se pudieron buscar personas por nombre.');
  } finally {
    searching.value = false;
  }
}

function searchByName() {
  if (nameQuery.value.trim().length < 2) {
    searchError.value = 'Ingresá al menos dos caracteres para buscar por nombre.';
    return;
  }
  hasMoreNameResults.value = false;
  fetchNameResults(1, false);
}

function loadMoreNameResults() {
  fetchNameResults(nextNamePage.value, true);
}

function mealFor(person, mealType) {
  return person.meals.find(meal => meal.tipo_comida === mealType) || null;
}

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
  searchError.value = '';
  feedback.value = null;
  try {
    const result = await deliveryService.addDeliveryToRegistration({
      dni: person.dni,
      tipo_comida: mealType
    });
    markApiConnected();
    registrationItems.value.push({
      person_id: result.person_id,
      tipo_comida: result.tipo_comida,
      tipo_menu: result.tipo_menu,
      name: person.name
    });
    feedback.value = { type: 'success', message: `${mealType} agregada para ${person.name}.` };
  } catch (error) {
    const message = handleRequestError(error, 'No se pudo agregar la comida a la entrega.');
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
    markApiConnected();
    confirmationOpen.value = false;
    registrationItems.value = [];
    searchPeople.value = [];
    searchPerformed.value = false;
    dniInput.value = '';
    nameQuery.value = '';
    feedback.value = {
      type: 'success',
      message: result.message || 'Entrega registrada correctamente.'
    };
    window.clearTimeout(returnToSearchTimer);
    returnToSearchTimer = window.setTimeout(resetToSearch, 4000);
  } catch (error) {
    confirmationError.value = handleRequestError(error, 'No se pudo registrar la entrega.');
  } finally {
    registering.value = false;
  }
}

function toggleTools() {
  toolsOpen.value = !toolsOpen.value;
  if (!toolsOpen.value) {
    activeTool.value = '';
    return;
  }
  activeTool.value = '';
  toolsError.value = '';
}

function closeTools() {
  toolsOpen.value = false;
  activeTool.value = '';
  toolsError.value = '';
}

async function openSummary() {
  if (!authStore.hasPermission('delivery_summary')) return;
  activeTool.value = 'summary';
  toolsLoading.value = true;
  toolsError.value = '';
  try {
    const result = await deliveryService.summary({ fecha: todayAsISODate() });
    daySummary.value = result.summary || [];
    markApiConnected();
  } catch (error) {
    toolsError.value = handleRequestError(error, 'No se pudo cargar el resumen de hoy.');
  } finally {
    toolsLoading.value = false;
  }
}

async function openRecentDeliveries() {
  if (!authStore.hasPermission('delivery_index')) return;
  activeTool.value = 'recent';
  toolsLoading.value = true;
  toolsError.value = '';
  try {
    const today = todayAsISODate();
    const result = await deliveryService.getDeliveries({
      page: 1,
      per_page: 8,
      fecha_desde: today,
      fecha_hasta: today
    });
    recentDeliveries.value = result.deliveries || [];
    markApiConnected();
  } catch (error) {
    toolsError.value = handleRequestError(error, 'No se pudieron cargar las entregas recientes.');
  } finally {
    toolsLoading.value = false;
  }
}

function toggleKioskMode() {
  kioskMode.value = !kioskMode.value;
  window.dispatchEvent(new CustomEvent('delivery-kiosk-mode-change', {
    detail: { enabled: kioskMode.value }
  }));
}

function handleNetworkStatus() {
  if (!navigator.onLine) apiConnected.value = false;
}

onMounted(() => {
  window.dispatchEvent(new CustomEvent('delivery-kiosk-mode-change', {
    detail: { enabled: kioskMode.value }
  }));
  window.addEventListener('offline', handleNetworkStatus);
  clockTimer = window.setInterval(() => {
    now.value = new Date();
    if (!mealSelectionManual.value) {
      selectedMealType.value = suggestedMealForHour(now.value.getHours(), now.value.getMinutes());
    }
  }, 30_000);
  restartInactivityTimer();
});

onUnmounted(() => {
  window.dispatchEvent(new CustomEvent('delivery-kiosk-mode-change', {
    detail: { enabled: false }
  }));
  window.removeEventListener('offline', handleNetworkStatus);
  window.clearTimeout(inactivityTimer);
  window.clearTimeout(returnToSearchTimer);
  window.clearInterval(clockTimer);
});
</script>

<style scoped>
.touch-target {
  min-height: 3rem;
}

@media (min-width: 640px) {
  .touch-target {
    min-height: 3.25rem;
  }
}

@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    scroll-behavior: auto !important;
    transition-duration: 0.01ms !important;
  }
}
</style>

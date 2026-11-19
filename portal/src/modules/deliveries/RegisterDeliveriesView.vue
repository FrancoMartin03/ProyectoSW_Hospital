<template>
  <Teleport to="body" :disabled="!kioskMode">
    <main
      class="registration-view min-h-screen text-hospital-text"
      :class="[
        kioskMode
          ? 'kiosk-mode fixed inset-0 z-[100] overflow-hidden bg-hospital-primary'
          : 'mx-auto w-full max-w-7xl p-4 md:p-6'
      ]"
      @pointerdown="restartInactivityTimer"
      @keydown="restartInactivityTimer"
    >
      <RegisterDeliveriesKiosk :enabled="kioskMode">
      <header class="kiosk-header anim-rise mb-5 flex flex-wrap items-center justify-between gap-3" style="--d: 0ms">
        <div class="flex items-center gap-3">
          <div class="brand-mark flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl bg-hospital-accent text-2xl text-hospital-on-accent">
            <i class="bi bi-cup-hot-fill" aria-hidden="true"></i>
          </div>
          <div>
            <p class="m-0 text-xs font-semibold uppercase tracking-widest text-hospital-accent">Sector Comedor</p>
            <h1 class="m-0 text-xl font-bold text-hospital-strong md:text-2xl">Registro de entregas</h1>
          </div>
        </div>

        <div class="flex items-center gap-2">
          <div class="hidden text-right sm:block">
            <p class="m-0 text-xl font-semibold text-hospital-strong">{{ currentDate }}</p>
            <p class="m-0 text-sm text-hospital-muted">{{ currentTime }}</p>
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
            class="kiosk-toggle touch-target inline-flex items-center gap-2 rounded-xl border border-hospital-border bg-hospital-secondary px-3 text-sm font-semibold text-hospital-strong cursor-pointer"
            :aria-pressed="kioskMode"
            @click="toggleKioskMode"
          >
            <i
              class="kiosk-toggle-icon bi"
              :class="kioskMode ? 'bi-fullscreen-exit' : 'bi-fullscreen'"
              aria-hidden="true"
            ></i>
            <span :key="`kiosk-label-${kioskMode}`" class="kiosk-toggle-label">
              {{ kioskMode ? 'Salir del modo kiosco' : 'Habilitar modo kiosco' }}
            </span>
          </button>
          <button
            type="button"
            class="options-trigger touch-target inline-flex items-center justify-center rounded-xl border border-hospital-border bg-hospital-secondary px-4 text-hospital-strong hover:border-hospital-accent cursor-pointer"
            aria-label="Abrir opciones de turno"
            title="Opciones de turno"
            @click="toggleTools"
          >
            <i class="options-trigger-icon bi bi-three-dots-vertical text-xl" aria-hidden="true"></i>
          </button>
        </div>
      </header>

      <div v-if="!canSearch" class="anim-rise rounded-2xl border border-red-500/40 bg-red-950/30 p-5 text-red-200" style="--d: 80ms" role="alert">
        No tenés permiso para consultar comidas autorizadas.
      </div>

      <div v-else class="kiosk-content grid flex-1 grid-cols-1 items-start gap-5 lg:grid-cols-[minmax(0,1.15fr)_minmax(320px,0.85fr)]">
        <section class="kiosk-left-panel space-y-5">
          <section class="meal-selector-panel anim-rise rounded-2xl border border-hospital-border bg-hospital-secondary p-4 shadow-xl md:p-6" style="--d: 80ms" aria-labelledby="meal-selector-title">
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
                class="touch-target rounded-xl border px-3 text-base font-semibold transition-colors cursor-pointer"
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

          <section class="search-panel anim-rise rounded-2xl border border-hospital-border bg-hospital-secondary p-4 shadow-xl md:p-6" style="--d: 160ms" aria-labelledby="person-search-title">
            <div class="mb-4">
              <h2 id="person-search-title" class="m-0 text-lg font-bold text-hospital-strong">Buscar entregas</h2>
              <p class="m-0 text-sm text-hospital-muted">Buscá por DNI, nombre y apellido, o sector.</p>
            </div>

            <div class="mb-4 grid grid-cols-2 gap-2 sm:grid-cols-3" role="group" aria-label="Tipo de búsqueda">
              <button
                v-if="canSearchDni"
                type="button"
                class="touch-target rounded-xl border text-base font-semibold transition-colors cursor-pointer"
                :class="searchMode === 'dni' ? 'border-hospital-accent bg-hospital-accent text-hospital-on-accent' : 'border-hospital-border bg-hospital-primary text-hospital-subtle hover:border-hospital-accent'"
                :aria-pressed="searchMode === 'dni'"
                @click="setSearchMode('dni')"
              >
                <i class="bi bi-123 mr-2" aria-hidden="true"></i>DNI
              </button>
              <button
                v-if="canSearchName"
                type="button"
                class="touch-target rounded-xl border text-base font-semibold transition-colors cursor-pointer"
                :class="searchMode === 'name' ? 'border-hospital-accent bg-hospital-accent text-hospital-on-accent' : 'border-hospital-border bg-hospital-primary text-hospital-subtle hover:border-hospital-accent'"
                :aria-pressed="searchMode === 'name'"
                @click="setSearchMode('name')"
              >
                <i class="bi bi-person mr-2" aria-hidden="true"></i>Nombre
              </button>
              <button
                v-if="canSearchSector"
                type="button"
                class="touch-target rounded-xl border text-base font-semibold transition-colors cursor-pointer"
                :class="searchMode === 'sector' ? 'border-hospital-accent bg-hospital-accent text-hospital-on-accent' : 'border-hospital-border bg-hospital-primary text-hospital-subtle hover:border-hospital-accent'"
                :aria-pressed="searchMode === 'sector'"
                @click="setSearchMode('sector')"
              >
                <i class="bi bi-building mr-2" aria-hidden="true"></i>Sector
              </button>
            </div>

            <Transition name="search-mode" mode="out-in">
            <div v-if="searchMode === 'dni'" key="dni" class="space-y-3">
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
              <p v-if="dniInput.length > 0 && !isValidDni" class="m-0 text-sm text-hospital-muted" aria-live="polite">
                Ingresá 7 u 8 dígitos para buscar.
              </p>

              <RegisterDeliveriesKiosk
                v-if="kioskMode"
                keypad
                @digit="appendDniDigit"
                @backspace="removeDniDigit"
                @clear="clearDni"
              />
            </div>

            <div v-else-if="searchMode === 'name'" key="name" class="space-y-3">
              <label for="person-name" class="block text-sm font-semibold text-hospital-subtle">Nombre o apellido</label>
              <input
                id="person-name"
                v-model="nameQuery"
                type="search"
                autocomplete="off"
                placeholder="Ej.: María Solís"
                class="touch-target w-full rounded-xl border border-hospital-border bg-hospital-primary px-4 text-lg text-hospital-strong placeholder:text-hospital-muted focus:border-hospital-accent focus:outline-none"
              >
              <p v-if="nameQuery.trim().length > 0 && nameQuery.trim().length < 2" class="m-0 text-sm text-hospital-muted" aria-live="polite">
                Escribí al menos 2 caracteres para buscar.
              </p>
            </div>

            <div v-else-if="searchMode === 'sector'" key="sector" class="space-y-3">
              <label for="delivery-sector" class="block text-sm font-semibold text-hospital-subtle">Sector</label>
              <select
                id="delivery-sector"
                v-model="selectedSectorId"
                class="touch-target w-full rounded-xl border border-hospital-border bg-hospital-primary px-4 text-base text-hospital-strong focus:border-hospital-accent focus:outline-none"
                :disabled="sectorsLoading"
              >
                <option value="" disabled>
                  {{ sectorsLoading ? 'Cargando sectores…' : 'Seleccioná un sector' }}
                </option>
                <option v-for="sector in sectors" :key="sector.sector_id" :value="String(sector.sector_id)">
                  {{ sector.nombre }}
                </option>
              </select>
              <p v-if="sectorsLoading" class="m-0 text-sm text-hospital-muted" role="status">
                Cargando sectores…
              </p>
              <p v-else-if="sectors.length === 0 && !searchError" class="m-0 text-sm text-hospital-muted">
                No hay sectores disponibles.
              </p>
            </div>
            </Transition>

            <div v-if="searchError" class="mt-4 rounded-xl border border-red-500/40 bg-red-950/30 p-3 text-sm text-red-200" role="alert">
              {{ searchError }}
            </div>
          </section>

          <section v-if="searchPerformed" class="results-panel space-y-3" aria-live="polite" :aria-busy="searching">
            <p v-if="searching" class="m-0 rounded-2xl border border-hospital-border bg-hospital-secondary p-4 text-center text-hospital-muted" role="status">
              Buscando…
            </p>
            <div v-if="searchPeople.length === 0 && !searching && !searchError" class="rounded-2xl border border-hospital-border bg-hospital-secondary p-5 text-center text-hospital-muted">
              {{ searchMode === 'sector' ? 'No hay comidas autorizadas pendientes para el sector seleccionado.' : 'No se encontraron personas o comidas autorizadas para hoy.' }}
            </div>

            <article
              v-for="(person, index) in searchPeople"
              :key="person.dni"
              class="anim-rise rounded-2xl border border-hospital-border bg-hospital-secondary p-4 shadow-lg md:p-5"
              :style="{ '--d': `${Math.min(index, 6) * 50}ms` }"
            >
              <div class="mb-4 flex flex-wrap items-start justify-between gap-2 border-b border-hospital-border/70 pb-3">
                <div>
                  <h3 class="m-0 text-xl font-bold text-hospital-strong">{{ person.name }}</h3>
                  <p class="m-0 font-mono text-base text-hospital-subtle">DNI {{ person.dni }}</p>
                </div>
                <span v-if="searchMode !== 'sector'" class="rounded-full border border-hospital-border bg-hospital-primary px-3 py-2 text-sm text-hospital-subtle">
                  {{ selectedMealType }}
                </span>
              </div>

              <div v-if="searchMode === 'sector'" class="space-y-3">
                <article
                  v-for="(meal, mealIndex) in person.meals"
                  :key="`${person.dni}-${meal.tipo_comida}`"
                  class="anim-rise flex flex-col gap-3 rounded-xl border border-hospital-border bg-hospital-primary p-3 sm:flex-row sm:items-center sm:justify-between"
                  :style="{ '--d': `${Math.min(mealIndex, 8) * 45}ms` }"
                >
                  <div class="min-w-0">
                    <p class="m-0 text-lg font-bold text-hospital-strong">
                      {{ meal.tipo_comida }} · Menú {{ meal.tipo_menu }}
                    </p>
                    <p class="meal-status m-0 mt-1 inline-flex w-fit items-center gap-2 rounded-full border border-amber-700 bg-amber-950/80 px-3 py-1 text-base font-semibold text-amber-400 shadow-sm light:border-amber-300 light:bg-amber-100 light:text-amber-700" role="status">
                      <i class="bi bi-hourglass-split" aria-hidden="true"></i>
                      Pendiente
                    </p>
                  </div>
                  <button
                    v-if="authStore.hasPermission('delivery_register_add')"
                    type="button"
                    class="touch-target shrink-0 rounded-xl bg-hospital-accent px-5 text-base font-bold text-hospital-on-accent hover:bg-hospital-accent-hover disabled:cursor-not-allowed disabled:opacity-50"
                    :disabled="!canAddMeal(person, meal.tipo_comida) || addingMealKey === mealKey(person.dni, meal.tipo_comida)"
                    @click="addMealToRegistration(person, meal.tipo_comida)"
                  >
                    <i class="bi mr-2" :class="isMealQueued(person.dni, meal.tipo_comida) ? 'bi-check2' : 'bi-plus-lg'" aria-hidden="true"></i>
                    {{ addButtonLabel(person, meal.tipo_comida) }}
                  </button>
                </article>
              </div>

              <div v-else class="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
                <div class="min-w-0">
                  <template v-if="mealFor(person, selectedMealType)">
                    <p class="m-0 text-lg font-bold text-hospital-strong">
                      {{ selectedMealType }} · Menú {{ mealFor(person, selectedMealType).tipo_menu }}
                    </p>
                    <p
                      class="meal-status m-0 mt-1 inline-flex w-fit items-center gap-2 rounded-full border px-3 py-1 text-base font-semibold shadow-sm"
                      :class="mealFor(person, selectedMealType).entregada
                        ? 'border-hospital-border bg-hospital-soft text-hospital-accent'
                        : 'border-amber-700 bg-amber-950/80 text-amber-400 light:border-amber-300 light:bg-amber-100 light:text-amber-700'"
                      role="status"
                    >
                      <i
                        class="bi"
                        :class="mealFor(person, selectedMealType).entregada ? 'bi-check2' : 'bi-hourglass-split'"
                        aria-hidden="true"
                      ></i>
                      {{ mealFor(person, selectedMealType).entregada ? 'Entregada' : 'Pendiente' }}
                    </p>
                  </template>
                  <p
                    v-else
                    class="meal-status m-0 mt-1 inline-flex w-fit items-center gap-2 rounded-full border border-red-800 bg-red-950/80 px-3 py-1 text-base font-semibold text-red-400 shadow-sm light:border-red-300 light:bg-red-100 light:text-red-600"
                    role="status"
                  >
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

        <aside class="kiosk-right-panel anim-rise space-y-5 lg:sticky lg:top-5" style="--d: 200ms">
          <section class="registration-panel rounded-2xl border border-hospital-border bg-hospital-secondary p-4 shadow-xl md:p-5" aria-labelledby="registration-title">
            <div class="mb-4 flex items-center justify-between gap-3">
              <div>
                <h2 id="registration-title" class="m-0 text-lg font-bold text-hospital-strong">Entrega en curso</h2>
                <p class="m-0 text-sm text-hospital-muted">{{ registrationItems.length }} comida(s) agregada(s)</p>
              </div>
              <span class="flex h-11 min-w-11 items-center justify-center rounded-full bg-hospital-soft px-3 text-lg font-bold text-hospital-accent">
                {{ registrationItems.length }}
              </span>
            </div>

            <TransitionGroup
              tag="ul"
              name="registration-item"
              class="registration-list m-0 max-h-80 list-none space-y-2 overflow-y-auto p-0"
              aria-live="polite"
            >
              <li v-if="registrationItems.length === 0" key="empty" class="rounded-xl border border-dashed border-hospital-border p-5 text-center text-sm text-hospital-muted">
                Buscá una persona y agregá una comida autorizada.
              </li>
              <li
                v-for="item in registrationItems"
                :key="mealKey(item.person_id, item.tipo_comida)"
                class="anim-rise flex items-center justify-between gap-3 rounded-xl border border-hospital-border bg-hospital-primary p-3"
              >
                <div class="min-w-0">
                  <p class="m-0 truncate font-semibold text-hospital-strong">{{ item.name }}</p>
                  <p class="m-0 text-sm text-hospital-subtle">DNI {{ item.person_id }} · {{ item.tipo_comida }}</p>
                  <p class="m-0 text-xs text-hospital-muted">Menú {{ item.tipo_menu }}</p>
                </div>
                <button
                  type="button"
                  class="remove-delivery-button touch-target shrink-0 rounded-lg border border-red-800 bg-red-950/30 px-3 text-red-400 light:border-red-300 light:bg-red-100 light:text-red-700 cursor-pointer"
                  :aria-label="`Quitar ${item.tipo_comida} de ${item.name}`"
                  @click="removeRegistrationItem(item)"
                >
                  <i class="bi bi-trash3" aria-hidden="true"></i>
                </button>
              </li>
            </TransitionGroup>

            <button
              v-if="registrationItems.length > 0"
              type="button"
              class="touch-target mt-4 w-full rounded-xl bg-hospital-accent text-lg font-bold text-hospital-on-accent hover:bg-hospital-accent-hover disabled:cursor-not-allowed disabled:opacity-50 cursor-pointer"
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

          <div v-if="feedback" class="anim-rise rounded-2xl border p-4 text-base font-semibold" style="--d: 260ms" :class="feedback.type === 'success' ? 'border-emerald-500/40 bg-emerald-950/30 text-emerald-200' : 'border-red-500/40 bg-red-950/30 text-red-200'" role="status">
            <i class="bi mr-2" :class="feedback.type === 'success' ? 'bi-check-circle-fill' : 'bi-exclamation-triangle-fill'" aria-hidden="true"></i>
            {{ feedback.message }}
          </div>
        </aside>
      </div>
      </RegisterDeliveriesKiosk>

    <RegisterDeliveriesModal
      :open="toolsOpen"
      title="Opciones del turno"
      description="Seleccioná lo que desees visualizar del turno de hoy"
      icon="bi-grid-1x2-fill"
      size="xl"
      body-class="p-5 sm:p-7"
      @close="closeTools"
    >
        <div class="mb-5 grid grid-cols-1 gap-3 sm:grid-cols-2">
          <button
            v-if="authStore.hasPermission('delivery_summary')"
            type="button"
            class="tool-option touch-target flex items-center gap-3 rounded-2xl border p-3 text-left cursor-pointer"
            :class="activeTool === 'summary' ? 'border-hospital-accent bg-hospital-soft text-hospital-strong' : 'border-hospital-border bg-hospital-primary text-hospital-subtle'"
            :aria-pressed="activeTool === 'summary'"
            @click="openSummary"
          >
            <span class="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-hospital-soft text-xl text-hospital-accent">
              <i class="bi bi-bar-chart-line-fill" aria-hidden="true"></i>
            </span>
            <span class="min-w-0 flex-1">
              <span class="block font-bold text-hospital-strong">Resumen del día</span>
              <span class="block text-xs text-hospital-muted">Autorizadas y entregadas</span>
            </span>
            <i v-if="activeTool === 'summary'" class="text-hospital-accent" aria-hidden="true"></i>
          </button>
          <button
            v-if="authStore.hasPermission('delivery_index')"
            type="button"
            class="tool-option touch-target flex items-center gap-3 rounded-2xl border p-3 text-left cursor-pointer"
            :class="activeTool === 'recent' ? 'border-hospital-accent bg-hospital-soft text-hospital-strong' : 'border-hospital-border bg-hospital-primary text-hospital-subtle'"
            :aria-pressed="activeTool === 'recent'"
            @click="openRecentDeliveries"
          >
            <span class="flex h-12 w-12 shrink-0 items-center justify-center rounded-xl bg-hospital-soft text-xl text-hospital-accent">
              <i class="bi bi-clock-history" aria-hidden="true"></i>
            </span>
            <span class="min-w-0 flex-1">
              <span class="block font-bold text-hospital-strong">Entregas recientes</span>
              <span class="block text-xs text-hospital-muted">Registradas durante el día</span>
            </span>
            <i v-if="activeTool === 'recent'" class="text-hospital-accent" aria-hidden="true"></i>
          </button>
        </div>

        <div v-if="activeTool === 'summary'" class="tools-content anim-rise" style="--d: 0ms">
          <p v-if="toolsLoading" class="py-6 text-center text-hospital-muted" role="status">Cargando resumen…</p>
          <p v-else-if="toolsError" class="rounded-xl border border-red-500/40 bg-red-950/30 p-3 text-red-200" role="alert">{{ toolsError }}</p>
          <template v-else>
            <div class="mb-4 grid grid-cols-2 gap-3">
              <div class="tools-stat rounded-2xl border border-hospital-border bg-hospital-primary p-4">
                <i class="bi bi-shield-check text-hospital-accent" aria-hidden="true"></i>
                <p class="m-0 text-sm text-hospital-muted">Autorizadas hoy</p>
                <p class="m-0 text-3xl font-bold text-hospital-accent">{{ summaryTotals.authorized }}</p>
              </div>
              <div class="tools-stat rounded-2xl border border-hospital-border bg-hospital-primary p-4">
                <i class="bi bi-check2-circle text-emerald-400" aria-hidden="true"></i>
                <p class="m-0 text-sm text-hospital-muted">Entregadas hoy</p>
                <p class="m-0 text-3xl font-bold text-emerald-400">{{ summaryTotals.delivered }}</p>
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

        <div v-if="activeTool === 'recent'" class="tools-content anim-rise" style="--d: 0ms">
          <p v-if="toolsLoading" class="py-6 text-center text-hospital-muted" role="status">Cargando entregas…</p>
          <p v-else-if="toolsError" class="rounded-xl border border-red-500/40 bg-red-950/30 p-3 text-red-200" role="alert">{{ toolsError }}</p>
          <ul v-else-if="recentDeliveries.length" class="m-0 list-none space-y-2 p-0">
            <li v-for="delivery in recentDeliveries" :key="delivery.entrega_id" class="flex items-center justify-between gap-3 rounded-2xl border border-hospital-border bg-hospital-primary p-3">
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
        <template #footer>
          <button type="button" class="tool-option touch-target rounded-xl border border-red-500/40 bg-red-950/20 px-4 font-semibold text-red-300 light:text-red-700 hover:border-red-400 hover:bg-red-950/40 cursor-pointer" @click="authStore.logout()">
            <i class="bi bi-box-arrow-right mr-2" aria-hidden="true"></i>Cerrar sesión
          </button>
        </template>
    </RegisterDeliveriesModal>

    <RegisterDeliveriesModal
      :open="confirmationOpen"
      title="Confirmar entrega"
      description="Revisá las personas, comidas y menú antes de registrar."
      icon="bi-clipboard-check-fill"
      size="lg"
      :z-index="130"
      :busy="registering"
      :close-disabled="registering"
      body-class="p-4 sm:p-5 md:p-6"
      @close="closeConfirmation"
    >
        <ul class="confirmation-items mb-5 m-0 max-h-48 list-none space-y-2 overflow-y-auto p-0 sm:max-h-56">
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

        <template #footer>
          <button type="button" class="confirmation-button touch-target w-full rounded-xl border border-hospital-border bg-hospital-primary px-5 font-semibold text-hospital-subtle sm:w-auto" :disabled="registering" @click="closeConfirmation">
            Volver
          </button>
          <button
            type="button"
            class="confirmation-button touch-target w-full rounded-xl bg-hospital-accent px-5 font-bold text-hospital-on-accent sm:w-auto"
            :disabled="registering || !authStore.hasPermission('delivery_register')"
            @click="confirmRegistration"
          >
            <i class="bi bi-check2-circle mr-2" aria-hidden="true"></i>
            {{ registering ? 'Registrando…' : 'Confirmar entrega' }}
          </button>
        </template>
    </RegisterDeliveriesModal>
    </main>
  </Teleport>
</template>

<script setup>
import { computed, onMounted, onUnmounted, reactive, ref } from 'vue';
import { deliveryService } from '../../services/deliveryService';
import RegisterDeliveriesKiosk from './RegisterDeliveriesKiosk.vue';
import RegisterDeliveriesModal from './RegisterDeliveriesModal.vue';
import { useDeliveryPersonSearch } from '../../composables/useDeliveryPersonSearch';
import { useDeliveryTurnTools } from '../../composables/useDeliveryTurnTools';
import { useAuthStore } from '../../stores/authStore';
import { useConfigStore } from '../../stores/configStore';

const authStore = useAuthStore();
const mealTypes = ['Desayuno', 'Almuerzo', 'Merienda', 'Cena'];
const kioskMode = ref(false);
const now = ref(new Date());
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
const {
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
} = useDeliveryPersonSearch({
  authStore,
  todayAsISODate,
  onApiConnected: markApiConnected,
  onRequestError: handleRequestError
});
const {
  toolsOpen,
  activeTool,
  toolsLoading,
  toolsError,
  daySummary,
  recentDeliveries,
  summaryTotals,
  toggleTools,
  closeTools,
  openSummary,
  openRecentDeliveries
} = useDeliveryTurnTools({
  authStore,
  todayAsISODate,
  onApiConnected: markApiConnected,
  onRequestError: handleRequestError
});
const inactivityTimeout = 60_000;
let inactivityTimer;
let returnToSearchTimer;
let clockTimer;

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
const canSearch = computed(() => canSearchDni.value || canSearchName.value || canSearchSector.value);
const registrationPeople = computed(() => {
  const people = new Map();
  for (const item of registrationItems.value) {
    if (!people.has(item.person_id)) {
      people.set(item.person_id, { dni: item.person_id, name: item.name });
    }
  }
  return [...people.values()];
});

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
    const wait = (from - minutes + 24 * 60) % (24 * 60);
    if (wait < nextWait) {
      nextMeal = meal;
      nextWait = wait;
    }
  }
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
  clearSearch(true);
  selectedMealType.value = suggestedMealForHour(now.value.getHours(), now.value.getMinutes());
  mealSelectionManual.value = false;
  feedback.value = null;
  thirdParty.dni = '';
  thirdParty.nombre = '';
  thirdParty.apellido = '';
  restartInactivityTimer();
}

function selectMealType(mealType) {
  selectedMealType.value = mealType;
  mealSelectionManual.value = true;
}

function markApiConnected() {
  apiConnected.value = true;
}

function handleRequestError(error, fallback) {
  if (!error.response) apiConnected.value = false;
  else apiConnected.value = true;
  return error.response?.data?.error || fallback;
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
    clearSearch();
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
.anim-rise {
  animation: rise 0.6s cubic-bezier(0.22, 1, 0.36, 1) backwards;
  animation-delay: var(--d, 0ms);
}

.search-mode-enter-active,
.search-mode-leave-active {
  transition: opacity 0.24s ease, transform 0.24s cubic-bezier(0.22, 1, 0.36, 1);
}

.search-mode-enter-from {
  opacity: 0;
  transform: translateY(8px) scale(0.99);
}

.search-mode-leave-to {
  opacity: 0;
  transform: translateY(-6px) scale(0.99);
}

@keyframes rise {
  from { opacity: 0; transform: translateY(14px); }
  to { opacity: 1; transform: translateY(0); }
}

.registration-item-leave-active {
  animation: registration-item-leave 0.22s ease-in forwards;
}

.registration-item-move {
  transition: transform 0.3s ease;
}

@keyframes registration-item-leave {
  to { opacity: 0; transform: translateY(-8px) scale(0.98); }
}

.remove-delivery-button {
  transition: transform 0.22s cubic-bezier(0.34, 1.56, 0.64, 1), box-shadow 0.2s ease, border-color 0.2s ease, background-color 0.2s ease;
}

.remove-delivery-button i {
  display: inline-block;
  transition: transform 0.22s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.remove-delivery-button:focus-visible {
  outline: 2px solid var(--accent);
  outline-offset: 2px;
}

.options-trigger-icon {
  display: inline-block;
  transition: transform 0.35s cubic-bezier(0.34, 1.56, 0.64, 1);
}

.options-trigger:hover .options-trigger-icon,
.options-trigger:focus-visible .options-trigger-icon {
  transform: rotate(90deg) scale(1.12);
}

button.touch-target {
  cursor: pointer;
}

.touch-target {
  min-height: 3rem;
  min-width: 3rem;
}

@media (min-width: 640px) {
  .touch-target {
    min-height: 3.25rem;
  }
}

@media (hover: hover) {
  .remove-delivery-button:hover {
    transform: translateY(-2px) scale(1.05);
    box-shadow: 0 6px 16px color-mix(in srgb, #ef4444 24%, transparent);
  }

  .remove-delivery-button:hover i {
    transform: rotate(-8deg) scale(1.12);
  }
}

.remove-delivery-button:active {
  transform: scale(0.96);
}

@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    scroll-behavior: auto !important;
    transition-duration: 0.01ms !important;
  }

  .anim-rise {
    animation: none !important;
  }

  .search-mode-enter-active,
  .search-mode-leave-active {
    transition: none;
  }

  .options-trigger:hover .options-trigger-icon,
  .options-trigger:active .options-trigger-icon,
  .remove-delivery-button:hover,
  .remove-delivery-button:active,
  .remove-delivery-button:hover i {
    transform: none;
  }
}
</style>

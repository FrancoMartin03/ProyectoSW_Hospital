<template>
  <section class="flex items-center justify-center p-6 min-h-[60vh]">
    <div class="max-w-md text-center space-y-4">
      <p class="text-6xl font-bold text-hospital-accent">403</p>
      <h1 class="text-2xl font-semibold">Acceso denegado</h1>
      <p class="text-hospital-subtle">Tu rol no tiene permiso para ver esta sección.</p>
      <router-link :to="{ name: 'home' }" class="inline-block rounded-xl px-5 py-3 bg-hospital-accent text-hospital-on-accent font-semibold">
        Volver al inicio
      </router-link>
    </div>
  </section>
</template>
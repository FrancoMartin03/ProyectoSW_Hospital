<script setup>
    import { useRoute} from 'vue-router';
    const route = useRoute(); //Esto es para mostrar qué direc. intentó abrir
</script>

<template>
    <main class="min-h-screen flex items-center justify-center p-6">
        <section class = "max-w-md text-center space-y-4">
            <p class="text-6xl font-bold text-hospital-accent">404</p>
            <h1 class="text-2xl font-semibold">Página no encontrada</h1>
            <p class="text-hospital-subtle">
                La dirección <code>{{ route.fullPath }}</code> no existe o fue eliminada. Por favor, verifica la URL o regresa a la página de inicio.
            </p>
            <router-link :to="{ name: 'home' }" class="inline-block rounded-xl px-5 py-3 bg-hospital-accent text-hospital-on-accent font-semibold">
                Volver al inicio
            </router-link>
        </section>
    </main>
</template>
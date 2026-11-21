<!-- src/components/common/AvisosLista.vue -->
<!-- Muestra los avisos comunes (useAvisos) arriba a la derecha; éxito e info se van solos, error y advertencia con la X. -->
<template>
  <div class="fixed top-4 left-4 right-4 sm:left-auto sm:w-[28rem] z-[70] flex flex-col gap-2 pointer-events-none">
    <div
      v-for="a in avisos.lista"
      :key="a.id"
      class="pointer-events-auto flex items-start gap-3 rounded-xl border p-4 text-base shadow-xl backdrop-blur-md"
      :class="TIPOS[a.tipo].clases"
      :role="a.tipo === 'error' || a.tipo === 'advertencia' ? 'alert' : 'status'"
    >
      <i class="bi text-xl leading-none mt-0.5" :class="TIPOS[a.tipo].icono"></i>
      <p class="m-0 flex-1 font-semibold">{{ a.texto }}</p>
      <button type="button" class="shrink-0 -m-2 min-w-11 min-h-11 flex items-center justify-center rounded-xl cursor-pointer opacity-80 hover:opacity-100 hover:bg-hospital-border/40" aria-label="Cerrar aviso" @click="avisos.cerrar(a.id)">
        <i class="bi bi-x-lg text-lg"></i>
      </button>
    </div>
  </div>
</template>

<script setup>
import { useAvisos } from '../../stores/avisosStore';

const avisos = useAvisos();
const TIPOS = {
  exito: { icono: 'bi-check-circle-fill', clases: 'bg-hospital-soft border-hospital-border text-hospital-accent' },
  error: { icono: 'bi-exclamation-triangle-fill', clases: 'bg-red-950/80 light:bg-red-100 text-red-400 light:text-red-700 border-red-800 light:border-red-300' },
  advertencia: { icono: 'bi-exclamation-circle-fill', clases: 'bg-amber-950/80 light:bg-amber-100 text-amber-400 light:text-amber-700 border-amber-700 light:border-amber-300' },
  info: { icono: 'bi-info-circle-fill', clases: 'bg-hospital-secondary border-hospital-border text-hospital-text' }
};
</script>

<!-- src/modules/authorizations/EstadoBadge.vue -->
<!-- Badge de estado de un pedido (Confirmado/Autorizado/Rechazado) o de una solicitud
     (Pendiente/Autorizada/Rechazada/Entregada), con los mismos colores que Personal. -->
<template>
  <span
    class="inline-block px-2.5 py-0.5 rounded-full text-xs font-semibold border shadow-sm whitespace-nowrap"
    :class="estilo.clases"
  >
    <i v-if="estilo.icono" class="bi mr-1" :class="estilo.icono"></i>{{ estilo.texto }}
  </span>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  estado: { type: String, required: true }
});

const AMARILLO = 'bg-amber-950/80 light:bg-amber-100 text-amber-400 light:text-amber-700 border-amber-700 light:border-amber-300';
const VERDE = 'bg-emerald-950/80 light:bg-emerald-100 text-emerald-400 light:text-emerald-700 border-emerald-800 light:border-emerald-300';
const ROJO = 'bg-red-950/80 light:bg-red-100 text-red-400 light:text-red-600 border-red-800 light:border-red-300';
const NEUTRO = 'bg-hospital-soft text-hospital-accent border-hospital-border';

// "Confirmado" es el pedido que espera revisión: se muestra en ámbar para que se note que falta autorizarlo
const ESTILOS = {
  Confirmado: { texto: 'Confirmado', clases: AMARILLO, icono: 'bi-hourglass-split' },
  Autorizado: { texto: 'Autorizado', clases: VERDE },
  Rechazado: { texto: 'Rechazado', clases: ROJO },
  Pendiente: { texto: 'Pendiente', clases: AMARILLO },
  Autorizada: { texto: 'Autorizada', clases: VERDE },
  Rechazada: { texto: 'Rechazada', clases: ROJO },
  Entregada: { texto: 'Entregada', clases: NEUTRO, icono: 'bi-check2' }
};

const estilo = computed(() => ESTILOS[props.estado] ?? { texto: props.estado, clases: NEUTRO });
</script>

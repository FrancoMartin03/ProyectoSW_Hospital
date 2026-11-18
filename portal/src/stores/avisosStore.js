// Mecanismo común de mensajes: avisos que se van solos (éxito, error, advertencia, info)
// y una confirmación que devuelve una promesa. AppLayout monta una sola vez lo que los muestra.
import { defineStore } from 'pinia';

let ultimoId = 0;

export const useAvisos = defineStore('avisos', {
  state: () => ({ lista: [], confirmacion: { abierta: false } }),
  actions: {
    agregar(tipo, texto) {
      const id = ++ultimoId;
      this.lista.push({ id, tipo, texto });
      // error y advertencia quedan hasta que se cierran a mano
      if (tipo === 'exito' || tipo === 'info') setTimeout(() => this.cerrar(id), 6000);
    },
    cerrar(id) {
      this.lista = this.lista.filter((a) => a.id !== id);
    },
    exito(texto) { this.agregar('exito', texto); },
    error(texto) { this.agregar('error', texto); },
    advertencia(texto) { this.agregar('advertencia', texto); },
    info(texto) { this.agregar('info', texto); },

    // await confirmar('Se va a ...', { titulo, textoConfirmar, peligro }) → true / false
    confirmar(mensaje, opciones = {}) {
      if (this.confirmacion.abierta) this.confirmacion.responder(false); // nunca dos a la vez
      return new Promise((resolve) => {
        this.confirmacion = {
          ...opciones,
          mensaje,
          abierta: true,
          responder: (ok) => { this.confirmacion.abierta = false; resolve(ok); }
        };
      });
    }
  }
});

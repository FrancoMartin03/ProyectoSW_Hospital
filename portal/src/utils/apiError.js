export function leerError(err) {
  // Sin respuesta: se cayó la red o el servidor no contestó
  if (!err.response) {
    return { status: 0, mensaje: 'No hay conexión con el servidor. Probá de nuevo.', campos: {} }
  }
  const { status, data } = err.response
  const porDefecto = {
    400: 'Hay datos inválidos.',
    403: 'No tenés permisos para realizar esta operación.',
    404: 'El recurso no existe o fue eliminado.',
    409: 'Hubo un conflicto con el estado actual.',
    503: 'El sistema está en mantenimiento.',
  }
  return {
    status,
    mensaje: data?.error || porDefecto[status] || 'Ocurrió un error inesperado. Probá de nuevo.',
    campos: data?.campos || {},
  }
}
export const esReintentable = (err) => { const { status } = leerError(err); return status === 0 || (status >= 500 && status !== 503); };
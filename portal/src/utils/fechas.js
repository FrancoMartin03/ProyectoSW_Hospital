// src/utils/fechas.js
export function aDate(iso) {           // '2026-11-11' → Date local
  const [a, m, d] = iso.split('-').map(Number)
  return new Date(a, m - 1, d)
}
export function aIso(date) {           // Date → '2026-11-11'
  const p = (n) => String(n).padStart(2, '0')
  return `${date.getFullYear()}-${p(date.getMonth() + 1)}-${p(date.getDate())}`
}
export function sumarDias(iso, n) {
  const d = aDate(iso)
  d.setDate(d.getDate() + n)
  return aIso(d)
}
export function lunesDe(iso) {         // semana de lunes a domingo
  const d = aDate(iso)
  const dia = (d.getDay() + 6) % 7     // getDay(): 0 = domingo → lo paso a 0 = lunes
  return sumarDias(iso, -dia)
}
export function hoyIso() {
  return aIso(new Date())
}
export function formatoCorto(iso) {    // '2026-11-11' → 'mié 11/11/2026'
  return aDate(iso).toLocaleDateString('es-AR', { weekday: 'short', day: '2-digit', month: '2-digit', year: 'numeric' }).replace(',', '')
}
export function formatoLargo(iso) {    // '2026-11-11' → 'miércoles 11 de noviembre de 2026'
  return aDate(iso).toLocaleDateString('es-AR', {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
    year: 'numeric'
  })
}

const ZONA_HORARIA_ARGENTINA = 'America/Argentina/Buenos_Aires'

export function fechaHoraArgentinaIso(fecha = new Date()) {
  const partes = new Intl.DateTimeFormat('en-CA', {
    timeZone: ZONA_HORARIA_ARGENTINA,
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hourCycle: 'h23'
  }).formatToParts(fecha)

  const valor = tipo =>
    partes.find(parte => parte.type === tipo)?.value

  return `${valor('year')}-${valor('month')}-${valor('day')}T${valor('hour')}:${valor('minute')}:${valor('second')}`
}

export function vencioCortePedido(fechaPedido, horarioCorte, ahora = new Date()) {
  if (!fechaPedido || !horarioCorte) return false

  const fecha = new Date(`${fechaPedido}T00:00:00Z`)
  fecha.setUTCDate(fecha.getUTCDate() - 1)

  const diaLimite = fecha.toISOString().slice(0, 10)
  const horaLimite = String(horarioCorte).slice(0, 5)

  return fechaHoraArgentinaIso(ahora) > `${diaLimite}T${horaLimite}:00`
}

export function primeraFechaPedidoPermitida(horarioCorte, ahora = new Date()) {
  const hoyArgentina = fechaHoraArgentinaIso(ahora).slice(0, 10)
  let fecha = hoyArgentina

  while (vencioCortePedido(fecha, horarioCorte, ahora)) {
    const candidata = new Date(`${fecha}T00:00:00Z`)
    candidata.setUTCDate(candidata.getUTCDate() + 1)
    fecha = candidata.toISOString().slice(0, 10)
  }

  return fecha
}

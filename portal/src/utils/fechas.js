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
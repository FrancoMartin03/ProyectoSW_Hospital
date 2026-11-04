"""Validaciones de entrada del módulo de Autorización.

Las funciones no consultan la base: reciben textos (por ejemplo, request.args) y devuelven
(datos, errores), donde datos tiene los valores ya convertidos a tipos de Python y errores
es un diccionario {campo: mensaje}. Si errores está vacío, los datos son válidos.
"""
import re
from datetime import date

from src.core.enums.pedido_enum import EstadoPedido
from src.core.enums.solicitud_enum import CondicionSolicitud
from src.core.enums.tipoComida_enum import TipoComida
from src.core.enums.tipoMenu_enum import TipoMenuEnum
from src.core.utils.time import today_local

# Tope de pedidos por página. Cuando exista la configuración del sistema, se va a leer de ahí.
MAX_POR_PAGINA = 25

# AAAA-MM-DD exacto. date.fromisoformat solo no alcanza: desde Python 3.11 también acepta
# "20261104" o "2026-W45-3", que no son el formato que documenta la API.
# Se usa [0-9] y no \d porque \d también acepta dígitos de otros alfabetos.
_FORMATO_FECHA = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
_ENTERO = re.compile(r"[0-9]+")

_MENSAJE_FORMATO_FECHA = "La fecha debe tener el formato AAAA-MM-DD."

_TIPOS_COMIDA = {miembro.value.casefold(): miembro for miembro in TipoComida}
_TIPOS_MENU = {miembro.value.casefold(): miembro for miembro in TipoMenuEnum}
_ESTADOS = {miembro.value.casefold(): miembro for miembro in EstadoPedido}
# "todas" equivale a no filtrar por condición, por eso se normaliza a None.
_CONDICIONES = {
    "regular": CondicionSolicitud.REGULAR,
    "excepcion": CondicionSolicitud.EXCEPCION,
    "excepción": CondicionSolicitud.EXCEPCION,
    "todas": None,
}


def _texto(valor) -> str:
    """Devuelve el valor como texto sin espacios sobrantes; None se convierte en ''."""
    return "" if valor is None else str(valor).strip()


def _parsear_fecha(valor) -> tuple[date | None, str | None]:
    """Convierte un texto AAAA-MM-DD en date. Devuelve (fecha, mensaje_de_error)."""
    texto = _texto(valor)
    if not texto:
        return None, None
    if not _FORMATO_FECHA.fullmatch(texto):
        return None, _MENSAJE_FORMATO_FECHA
    try:
        return date.fromisoformat(texto), None
    except ValueError:  # formato correcto pero fecha inexistente, por ejemplo 2026-02-30
        return None, _MENSAJE_FORMATO_FECHA


def validar_rango_fechas(desde, hasta, *, obligatorio: bool, maximo_dias: int | None = None,
                         permitir_pasadas: bool = True, hoy: date | None = None) -> tuple[dict, dict]:
    """Valida un rango de fechas ISO (AAAA-MM-DD). Devuelve {"desde": date|None, "hasta": date|None} y errores.

    - obligatorio: las dos fechas tienen que venir. Si no es obligatorio, la que falta queda en None.
    - maximo_dias: cantidad máxima de días del rango, contando los dos extremos (inclusive).
      Con maximo_dias=7, de lunes a domingo (7 días) pasa; de lunes al lunes siguiente (8 días) no.
    - permitir_pasadas: si es False, la fecha desde no puede ser anterior a hoy.
    - hoy: fecha de referencia para probar la función; si es None, se usa today_local().

    Las claves de errores son "fecha_desde" y "fecha_hasta", los nombres de los parámetros de la API.
    """
    datos = {"desde": None, "hasta": None}
    errores = {}

    for clave, valor, campo in (("desde", desde, "fecha_desde"), ("hasta", hasta, "fecha_hasta")):
        fecha, error = _parsear_fecha(valor)
        if error:
            errores[campo] = error
        elif fecha is None and obligatorio:
            errores[campo] = "La fecha es obligatoria."
        else:
            datos[clave] = fecha

    fecha_desde, fecha_hasta = datos["desde"], datos["hasta"]

    if fecha_desde and fecha_hasta:
        if fecha_desde > fecha_hasta:
            errores["fecha_hasta"] = "La fecha hasta no puede ser anterior a la fecha desde."
        elif maximo_dias is not None and (fecha_hasta - fecha_desde).days + 1 > maximo_dias:
            errores["fecha_hasta"] = f"El rango no puede superar {maximo_dias} días."

    if not permitir_pasadas and fecha_desde and fecha_desde < (hoy or today_local()):
        errores["fecha_desde"] = "No se permiten fechas pasadas."

    return datos, errores


def _validar_opcion(args: dict, clave: str, opciones: dict, mensaje: str, datos: dict, errores: dict):
    """Busca el valor del parámetro en opciones sin distinguir mayúsculas. Vacío se normaliza a None."""
    texto = _texto(args.get(clave)).casefold()
    if not texto:
        datos[clave] = None
    elif texto in opciones:
        datos[clave] = opciones[texto]
    else:
        errores[clave] = mensaje


def _validar_entero(args: dict, clave: str, minimo: int, maximo: int | None, por_defecto,
                    mensaje: str, datos: dict, errores: dict):
    """Valida un entero opcional entre minimo y maximo (inclusive). Vacío usa el valor por defecto."""
    texto = _texto(args.get(clave))
    if not texto:
        datos[clave] = por_defecto
        return
    # La expresión regular rechaza "-1", "+3", "1.0" y "abc" antes de convertir.
    numero = int(texto) if _ENTERO.fullmatch(texto) else None
    if numero is None or numero < minimo or (maximo is not None and numero > maximo):
        errores[clave] = mensaje
    else:
        datos[clave] = numero


def validar_filtros_listado(args: dict) -> tuple[dict, dict]:
    """Valida los filtros de GET /api/authorizations y los normaliza a tipos de Python.

    Devuelve siempre todas las claves en datos: fecha_desde, fecha_hasta, sector_id, tipo_comida,
    tipo_menu, condicion y estado (None si no se filtra), page (1 por defecto) y per_page
    (MAX_POR_PAGINA por defecto).
    """
    datos = {}
    errores = {}

    fechas, errores_fechas = validar_rango_fechas(
        args.get("fecha_desde"), args.get("fecha_hasta"), obligatorio=False
    )
    datos["fecha_desde"] = fechas["desde"]
    datos["fecha_hasta"] = fechas["hasta"]
    errores.update(errores_fechas)

    _validar_entero(args, "sector_id", 1, None, None,
                    "El sector debe ser un número entero positivo.", datos, errores)
    _validar_opcion(args, "tipo_comida", _TIPOS_COMIDA,
                    "El tipo de comida debe ser Desayuno, Almuerzo, Merienda o Cena.", datos, errores)
    _validar_opcion(args, "tipo_menu", _TIPOS_MENU,
                    "El tipo de menú debe ser General, Vegetariano o Celiaco.", datos, errores)
    _validar_opcion(args, "condicion", _CONDICIONES,
                    "La condición debe ser Regular, Excepción o Todas.", datos, errores)
    _validar_opcion(args, "estado", _ESTADOS,
                    "El estado debe ser Confirmado, Autorizado o Rechazado.", datos, errores)
    _validar_entero(args, "page", 1, None, 1,
                    "La página debe ser un número entero mayor o igual a 1.", datos, errores)
    _validar_entero(args, "per_page", 1, MAX_POR_PAGINA, MAX_POR_PAGINA,
                    f"La cantidad por página debe ser un número entero entre 1 y {MAX_POR_PAGINA}.",
                    datos, errores)

    return datos, errores

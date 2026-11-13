"""Formato de entradas de pedidos. No consulta la base ni lanza errores HTTP."""
# Permite comprobar formatos de texto con expresiones regulares.
import re
# Permite comprobar si una fecha existe y calcular diferencias entre días.
from datetime import date

# Importa las opciones válidas de periodicidad.
from src.core.enums.periodicidad_enum import Periodicidad
# Importa los estados válidos de un pedido.
from src.core.enums.pedido_enum import EstadoPedido
# Importa los tipos de comida permitidos.
from src.core.enums.tipoComida_enum import TipoComida
# Importa los tipos de menú permitidos.
from src.core.enums.tipoMenu_enum import TipoMenuEnum

# Exige el formato AAAA-MM-DD; después se comprueba que la fecha exista.
_FECHA = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
# Acepta textos con entre 1 y 20 dígitos.
_DNI = re.compile(r"[0-9]{1,20}")

def _validar_fecha(valor, obligatorio=False):
    """Devuelve la fecha normalizada y un mensaje si es inválida."""
    # Prepara el resultado; queda vacío si la fecha no es válida.
    fecha = None
    # Empieza sin mensaje de error.
    error = None

    # Comprueba si el valor no fue enviado o está vacío.
    if valor is None or valor == "":
        # Si el campo es obligatorio, no permite dejarlo vacío.
        if obligatorio:
            # Guarda el mensaje para el campo vacío.
            error = "La fecha es obligatoria."
    # Comprueba que sea texto y respete todo el formato de fecha.
    elif not isinstance(valor, str) or not _FECHA.fullmatch(valor):
        # Informa el formato que debe enviar el cliente.
        error = "La fecha debe tener el formato AAAA-MM-DD."
    else:
        try:
            # Comprueba que la fecha exista y devuelve el texto normalizado.
            fecha = date.fromisoformat(valor).isoformat()
        # Captura fechas inexistentes, como el 30 de febrero.
        except ValueError:
            # Guarda el error de una fecha inexistente.
            error = "La fecha no existe."

    # Devuelve el resultado y el mensaje, sin modificar otros diccionarios.
    return fecha, error

def validar_exclusiones(excluir_fechas, desde, hasta):
    """Valida que las fechas de exclusión estén dentro del rango y sean válidas."""
    # Prepara el diccionario de errores por campo.
    errores = {}
    # Prepara la lista de datos validados.
    datos = []
    # Comprueba que las exclusiones lleguen como una lista.
    if not isinstance(excluir_fechas, list):
        # Asocia el error al campo de exclusiones.
        errores["excluir_fechas"] = "Las exclusiones deben ser una lista."
        # Devuelve los datos y los errores encontrados.
        return datos, errores
    # Si no hay fecha final, usa la inicial: el rango es de un solo día.
    fecha_hasta = hasta or desde
    # Recorre las exclusiones conservando la posición de cada una.
    for posicion, valor in enumerate(excluir_fechas):
        # Valida que cada exclusión sea una fecha y no esté vacía.
        fecha, error = _validar_fecha(valor, obligatorio=True)
        # Arma la clave que identifica la exclusión en el diccionario de errores.
        campo = f"excluir_fechas.{posicion}"
    
        # Comprueba si falló la validación de esa fecha.
        if error:
            # Guarda el mensaje en el campo correspondiente.
            errores[campo] = error
            # Salta el elemento inválido y sigue con el siguiente.
            continue

        # Comprueba si esa fecha ya se agregó a las exclusiones válidas.
        if fecha in datos:
            # Marca la segunda aparición de una fecha.
            errores[campo] = "Fecha repetida en la lista de exclusiones."
            # Salta el elemento inválido y sigue con el siguiente.
            continue

        # Rechaza fechas fuera del rango; sus extremos deben estar validados antes.
        if fecha < desde or (fecha_hasta and fecha > fecha_hasta):
            # Guarda el error de la exclusión que queda fuera del período.
            errores[campo] = "La fecha de exclusión debe estar dentro del rango del pedido."
            # Salta el elemento inválido y sigue con el siguiente.
            continue

        # Agrega la exclusión que pasó todas las comprobaciones.
        datos.append(fecha)
    # Comprueba el total solo si las exclusiones son válidas, únicas y están dentro del rango.
    if not errores:
        # Calcula cuántos días tiene el período, incluyendo ambos extremos.
        cantidad_dias = (
            date.fromisoformat(fecha_hasta) - date.fromisoformat(desde)
        ).days + 1

        # Si se excluyeron todos los días, no queda ninguno para crear.
        if len(datos) == cantidad_dias:
            # Asocia el error de selección vacía al campo de exclusiones.
            errores["excluir_fechas"] = (
                "Debe quedar al menos un día seleccionado."
            )
    # Devuelve los datos y los errores encontrados.
    return datos, errores

def _fecha(valor, campo, datos, errores, obligatorio=False):
    """Normaliza una fecha ISO estricta; registra errores por campo."""
    # Comprueba si el valor no fue enviado o está vacío.
    if valor is None or valor == "":
        # Si el campo es obligatorio, no permite dejarlo vacío.
        if obligatorio:
            # Guarda el error bajo el nombre del campo recibido.
            errores[campo] = "La fecha es obligatoria."
        else:
            # Guarda la ausencia de un dato opcional.
            datos[campo] = None
        return
    # Rechaza valores que no sean texto o no respeten el formato.
    if not isinstance(valor, str) or not _FECHA.fullmatch(valor):
        # Indica el formato esperado para ese campo.
        errores[campo] = "La fecha debe tener el formato AAAA-MM-DD."
        return
    try:
        # Comprueba la fecha y la guarda en el diccionario recibido.
        datos[campo] = date.fromisoformat(valor).isoformat()
    # Captura fechas inexistentes, como el 30 de febrero.
    except ValueError:
        # Asocia la fecha inexistente con su campo.
        errores[campo] = "La fecha no existe."


def validar_detalle_pedido(detalle):
    """Valida comidas y DNIs preservando el orden de entrada."""
    # Prepara el diccionario de errores por campo.
    errores = {}
    # Prepara la lista de datos validados.
    datos = []
    # Exige una lista no vacía con las comidas del pedido.
    if not isinstance(detalle, list) or not detalle:
        # Devuelve el error general del detalle cuando no se puede recorrer.
        return datos, {"detalle": "Debe incluir al menos una comida con personas."}
    # Recuerda las comidas vistas para detectar repeticiones.
    comidas = set()
    # Recorre cada comida y obtiene su posición.
    for posicion, item in enumerate(detalle):
        # Identifica qué elemento del detalle tiene el error.
        campo = f"detalle.{posicion}"
        # Comprueba que cada comida sea un objeto con sus campos.
        if not isinstance(item, dict):
            # Guarda el error en la posición del elemento inválido.
            errores[campo] = "Cada comida debe ser un objeto."
            # Salta el elemento inválido y sigue con el siguiente.
            continue
        # Obtiene el tipo de comida del elemento actual.
        comida = item.get("tipoComida")
        # Comprueba que la comida sea uno de los valores del enum.
        if not isinstance(comida, str) or comida not in {t.value for t in TipoComida}:
            # Señala el campo de comida que no es válido.
            errores[campo + ".tipoComida"] = "Tipo de comida no válido."
        # Comprueba si esa comida ya apareció en el detalle.
        elif comida in comidas:
            # Marca la comida que se envió más de una vez.
            errores[campo + ".tipoComida"] = "Tipo de comida repetido."
        else:
            # Registra la comida para detectar otra aparición.
            comidas.add(comida)
        # Obtiene la lista de DNIs para esa comida.
        personas = item.get("personas")
        # Prepara los DNIs válidos de esa comida, conservando su orden.
        dnis = []
        # Exige al menos un DNI dentro de una lista.
        if not isinstance(personas, list) or not personas:
            # Asocia el error con la lista de personas de esa comida.
            errores[campo + ".personas"] = "Debe incluir una lista no vacía de DNIs."
        else:
            # Recuerda los DNIs ya aceptados en esa comida.
            vistos = set()
            # Recorre cada DNI y su posición dentro de la lista.
            for indice, dni in enumerate(personas):
                # Identifica exactamente qué DNI tiene el error.
                clave = f"{campo}.personas.{indice}"
                # Comprueba el formato numérico del DNI, ignorando espacios en los extremos.
                if not isinstance(dni, str) or not _DNI.fullmatch(dni.strip()):
                    # Guarda el error de formato de ese DNI.
                    errores[clave] = "El DNI debe ser un texto de hasta 20 dígitos."
                    # Salta el elemento inválido y sigue con el siguiente.
                    continue
                # Quita espacios al inicio y al final del DNI.
                dni = dni.strip()
                # Comprueba si esa persona ya se incluyó en la misma comida.
                if dni in vistos:
                    # Guarda el error de la persona repetida.
                    errores[clave] = "DNI repetido en la misma comida."
                else:
                    # Registra el DNI para detectar duplicados posteriores.
                    vistos.add(dni)
                    # Agrega el DNI válido en su orden de llegada.
                    dnis.append(dni)
        # Arma la entrada normalizada de esa comida; si hubo errores, el servicio rechazará el pedido.
        datos.append({"tipoComida": comida, "personas": dnis})
    # Devuelve los datos y los errores encontrados.
    return datos, errores


def validar_crear_pedido(data):
    """Valida cuerpo de creación, fechas, periodicidad y detalle."""
    # Comprueba que el cuerpo JSON sea un objeto.
    if not isinstance(data, dict):
        # Devuelve un error general cuando no hay un objeto para validar.
        return {}, {"general": "Debe enviar un objeto JSON."}
    # Prepara por separado los datos normalizados y los errores.
    datos, errores = {}, {}
    # Obtiene la periodicidad enviada por el cliente.
    periodicidad = data.get("periodicidad")
    # Comprueba que la periodicidad exista en el enum.
    if not isinstance(periodicidad, str) or periodicidad not in {p.value for p in Periodicidad}:
        # Guarda el error en el campo de periodicidad.
        errores["periodicidad"] = "Periodicidad no válida."
    else:
        # Conserva la periodicidad válida.
        datos["periodicidad"] = periodicidad
    # Valida la fecha inicial obligatoria y guarda su resultado o error.
    _fecha(data.get("desde"), "desde", datos, errores, obligatorio=True)
    # Valida la fecha final opcional y guarda su resultado o error.
    _fecha(data.get("hasta"), "hasta", datos, errores)
    # Compara los extremos únicamente si las dos fechas son válidas.
    if datos.get("desde") and datos.get("hasta") and datos["hasta"] < datos["desde"]:
        # Marca que el rango está invertido.
        errores["hasta"] = "La fecha final no puede ser anterior a la inicial."
    # Valida las exclusiones solo si las fechas y el rango son válidos.
    if "desde" not in errores and "hasta" not in errores:
        exclusiones, errores_exclusiones = validar_exclusiones(
            data.get("excluir_fechas", []),
            datos["desde"],
            datos.get("hasta")
        )

        # Guarda las fechas excluidas y agrega sus errores.
        datos["excluir_fechas"] = exclusiones
        errores.update(errores_exclusiones)
    # Valida el detalle y guarda su versión normalizada.
    datos["detalle"], problemas = validar_detalle_pedido(data.get("detalle"))
    # Incorpora los errores del detalle al diccionario principal.
    errores.update(problemas)
    # Devuelve los datos y los errores encontrados.
    return datos, errores


def validar_actualizar_pedido(data):
    """Valida el detalle de una edición; la fecha del pedido no se modifica."""
    # Comprueba que el cuerpo JSON sea un objeto.
    if not isinstance(data, dict):
        # Devuelve un error general cuando no hay un objeto para validar.
        return {}, {"general": "Debe enviar un objeto JSON."}
    # Valida las comidas y los DNIs de la edición.
    detalle, errores = validar_detalle_pedido(data.get("detalle"))
    # Devuelve el detalle normalizado junto con sus errores.
    return {"detalle": detalle}, errores


def validar_filtros_pedidos(filters):
    """Valida rango y opciones de consulta, sin restringir fechas históricas."""
    # Comprueba que los filtros estén organizados en un diccionario.
    if not isinstance(filters, dict):
        # Devuelve un error general si no se pueden leer los filtros.
        return {}, {"general": "Los filtros no son válidos."}
    # Prepara por separado los datos normalizados y los errores.
    datos, errores = {}, {}
    # Recorre los dos extremos del rango usado para consultar.
    for campo in ("fechainicio", "fechafin"):
        # Valida la fecha y guarda el resultado bajo el nombre de su filtro.
        _fecha(filters.get(campo), campo, datos, errores)
    # Comprueba que el rango del listado no esté invertido.
    if datos.get("fechainicio") and datos.get("fechafin") and datos["fechafin"] < datos["fechainicio"]:
        # Guarda el error bajo el filtro de fecha final.
        errores["fechafin"] = "La fecha final no puede ser anterior a la inicial."
    # Recorre cada filtro y el enum que define sus opciones.
    for campo, enum in (("tipo_comida", TipoComida), ("tipo_menu", TipoMenuEnum), ("estado", EstadoPedido)):
        # Lee el valor del filtro actual.
        valor = filters.get(campo)
        # Comprueba si el valor no fue enviado o está vacío.
        if valor is None or valor == "":
            # Guarda la ausencia de un dato opcional.
            datos[campo] = None
        # Comprueba que el filtro sea una opción permitida.
        elif not isinstance(valor, str) or valor not in {item.value for item in enum}:
            # Guarda el error con el nombre del filtro.
            errores[campo] = "Opción no válida."
        else:
            # Conserva el valor válido del filtro.
            datos[campo] = valor
    # Devuelve los datos y los errores encontrados.
    return datos, errores

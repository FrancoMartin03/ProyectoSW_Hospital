import re
from datetime import time

from src.web.handlers.pagination import PAGE_SIZE_OPTIONS

COMIDAS = ("desayuno", "almuerzo", "merienda", "cena")

def validar_horario_corte(valor):
    """Valida que la hora ingresada sea válida"""
    datos = {}
    errores = {}

    #Exige una hora escrita como HH:MM.
    if not isinstance(valor, str) or not re.fullmatch(r"[0-9]{2}:[0-9]{2}", valor):
        errores["horario_corte"] = "El horario de corte debe tener el formato HH:MM."
    else:
        try:
            #Convierte el texto a una hora de Python.
            horas,minutos = valor.split(":")
            datos["horario_corte"] = time(int(horas), int(minutos))
        except ValueError:
            errores["horario_corte"] = "El horario de corte debe ser una hora válida."

    return datos, errores


def validar_parametros_generales(form):
    """Valida los registros por página y los horarios desde/hasta de cada comida."""
    datos = {}
    errores = {}

    per_page = form.get("per_page") or ""
    if not per_page.isdigit() or int(per_page) not in PAGE_SIZE_OPTIONS:
        opciones = ", ".join(str(opcion) for opcion in PAGE_SIZE_OPTIONS)
        errores["per_page"] = f"Los registros por página deben ser uno de estos valores: {opciones}."
    else:
        datos["per_page"] = int(per_page)

    for comida in COMIDAS:
        for extremo in ("desde", "hasta"):
            campo = f"{comida}_{extremo}"
            valor = form.get(campo)
            #Mismo formato que el horario de corte: HH:MM.
            if not isinstance(valor, str) or not re.fullmatch(r"[0-9]{2}:[0-9]{2}", valor):
                errores[campo] = f"El horario '{extremo}' de {comida} debe tener el formato HH:MM."
                continue
            try:
                horas, minutos = valor.split(":")
                datos[campo] = time(int(horas), int(minutos))
            except ValueError:
                errores[campo] = f"El horario '{extremo}' de {comida} debe ser una hora válida."

        #Si hasta es menor que desde, la comida cruza la medianoche; solo se rechaza que sean iguales.
        desde = datos.get(f"{comida}_desde")
        if desde is not None and desde == datos.get(f"{comida}_hasta"):
            errores[comida] = f"El horario de {comida} no puede empezar y terminar a la misma hora."

    return datos, errores

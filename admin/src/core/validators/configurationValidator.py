import re
from datetime import time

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

import re

def validar_crear_sector(data:dict) -> tuple[dict,dict]:
    """Valida y normaliza los datos de entrada para la creacion de un sector"""
    errores={}
    datos={}
    #validacion de nombre
    nombre=data.get("nombre") or data.get("nomb")
    if not nombre or not str(nombre).strip():
        errores["nombre"] = "Debe ingresar un nombre para el sector"
    else:
        nombre_limpio= str(nombre).strip()
        if len(nombre_limpio) > 100:
            errores["nombre"] = "El nombre ingresado supera los caracteres máximos (100)."
        elif not re.match(r'^[a-zA-ZáéíóúÁÉÍÓÚñÑ0-9\s().]+$', nombre_limpio):
            errores["nombre"] = "El nombre del sector solo puede contener letras, números, espacios, puntos y paréntesis."
        else:
            datos["nombre"] = nombre_limpio
    #validacion de descripcion
    desc=data.get("descripcion") or data.get("desc")
    if desc:
        desc_limpia=str(desc).strip()
        if len(desc_limpia) > 255:
            errores["descripcion"] = "La descripción supera los caracteres máximos (255)."
        else:
            datos["descripcion"] = desc_limpia
    else:
        datos["desc"]=None
    #validacion de jefes para ver si son enteros y eliminar los duplicados por las dudas
    jefes_id=data.get("jefes_ids") or []
    jefes_ids_limpios = []
    
    for item in jefes_id:
        try:
            jefes_ids_limpios.append(int(item))
        except (ValueError, TypeError):
            errores["jefes_ids"] = "Los identificadores de jefes seleccionados no son válidos."
            break
            
    if "jefes_ids" not in errores:
        datos["jefes_ids"] = list(set(jefes_ids_limpios))

    return datos, errores
from src.core.enums.tipoComida_enum import TipoComida

def validar_crear_cupo(data:dict) -> tuple[dict,dict]:
    """Valida los datos de entrada para crear o modificar un cupo."""
    errores={}
    datos={}

    if not isinstance(data, dict):
        errores["general"] = "Los datos proporcionados no son válidos."
        return datos, errores
    
    # validacion de sector_id, debe ser un entero positivo.
    sector_id=data.get("sector_id")

    if type(sector_id) is not int or sector_id <= 0:
        errores["sector_id"] = "El sector debe identificarse con un número entero positivo"
    else:
        datos["sector_id"] = sector_id

    # validación de comida, debe pertenecer a las opciones del sistema.
    tipo_comida=data.get("tipo_comida")

    if tipo_comida not in [tipo.value for tipo in TipoComida]:
        errores["tipo_comida"] = "Tipo de comida no válido"
    else:
        datos["tipo_comida"] = tipo_comida

    # validación de cantidad, debe ser un entero positivo.
    cantidad=data.get("cantidad")

    if type(cantidad) is not int or cantidad <= 0:
        errores["cantidad"] = "La cantidad debe ser un número entero positivo"
    else:
        datos["cantidad"] = cantidad

    return datos, errores
    
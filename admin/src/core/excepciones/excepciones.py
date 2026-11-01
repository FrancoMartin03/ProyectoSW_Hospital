
class NotFoundError(Exception): #no le pongo nada porque se le pasa un mensaje siempre
    """Excepción personalizada para indicar que un recurso no fue encontrado."""
    pass

class ValidationError(Exception):
    """Excepción personalizada para indicar que hubo un error de validación."""
    pass
class ConflictError(Exception):
    """Excepción personalizada para indicar que hubo un error de conflicto."""
    pass
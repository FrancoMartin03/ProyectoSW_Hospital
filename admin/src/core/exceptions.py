

class ForbiddenSectorError(Exception):
    """Excepción para cuando un usuario intenta acceder a un sector que no le pertenece."""

class AlreadyAuthorizedError(Exception):
    """Excepción para cuando un pedido no se puede modificar porque ya fue autorizado o rechazado."""

class DuplicatedRequestError(Exception):
    """Excepción para cuando un pedido no se puede crear porque ya existe otro para el mismo sector y fecha."""

class DuplicatedQuotaError(Exception):
    """Excepción para cuando un cupo no se puede crear porque ya existe otro para el mismo sector y tipo de comida."""
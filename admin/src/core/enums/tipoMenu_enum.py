import enum

class TipoMenuEnum(str, enum.Enum):
    GENERAL = 'General'
    VEGETARIANO = 'Vegetariano'
    CELIACO = 'Celiaco'
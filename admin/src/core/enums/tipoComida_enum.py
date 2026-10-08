import enum

class TipoComida(str, enum.Enum):
    DESAYUNO = "Desayuno"
    ALMUERZO = "Almuerzo"
    MERIENDA = "Merienda"
    CENA = "Cena"
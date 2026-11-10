from dataclasses import dataclass
from src.core.enums.pedido_enum import EstadoPedido
from src.core.modelos.cuotas.cuota import Cuota

@dataclass
class QuotaDTO:
    id: int
    cupo_maximo: int
    tipoComida: str
    fechaCreacion: str
    ultimaModificacion: str
    sector_id: int


    @staticmethod
    def from_entity(cuota: Cuota) -> 'QuotaDTO':
        return QuotaDTO(
            id=cuota.cuota_id,
            cupo_maximo=cuota.cupo_maximo,
            tipoComida=cuota.tipoComida.value,
            fechaCreacion=cuota.fechaCreacion.isoformat(),
            ultimaModificacion=cuota.ultimaModificacion.isoformat(),
            sector_id=cuota.sector_id
        )
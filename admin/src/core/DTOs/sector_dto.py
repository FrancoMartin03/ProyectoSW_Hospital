from dataclasses import dataclass
from src.core.modelos.sectores.sector import Sector

@dataclass
class SectorEntregaDTO:
    sector_id:int
    nomb:str
    desc:str
    estado:str
    @staticmethod
    def from_entity(sector : Sector) -> 'SectorEntregaDTO':
        return SectorEntregaDTO(
            sector_id= sector.sector_id,
            nomb=sector.nombre,
            desc=sector.descripcion,
            estado="Activo" if sector.activo else "Inactivo"
        )
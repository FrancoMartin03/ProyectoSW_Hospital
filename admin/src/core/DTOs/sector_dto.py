from dataclasses import dataclass, field
from typing import Optional
from src.core.modelos.sectores.sector import Sector

@dataclass
class SectorEntregaDTO:
    sector_id:int
    nomb:str
    desc:str
    estado:str
    activo: bool
    es_residentes: bool
    jefes: list = (None)
    fechacreacion: Optional[str] = None
    fecha_modificacion: Optional[str] = None
    @staticmethod
    def from_entity(sector : Sector) -> 'SectorEntregaDTO':
        todos_los_usuarios = sector.usuarios if sector.usuarios else []
        jefes_asignados = [#filtro por jefes de servicio
        usuario for usuario in todos_los_usuarios
        if hasattr(usuario, "rol") and usuario.rol and usuario.rol.nombre.strip().lower() == "jefe de servicio"
        ]
        return SectorEntregaDTO(
            sector_id= sector.sector_id,
            nomb=sector.nombre,
            desc=sector.descripcion,
            estado="Activo" if sector.activo else "Inactivo",
            activo=sector.activo,
            es_residentes=sector.es_residentes,
            jefes=jefes_asignados,
            fechacreacion=sector.fechaCreacion.strftime("%d/%m/%Y %H:%M"),
            fecha_modificacion=sector.ultimaModificacion.strftime("%d/%m/%Y %H:%M")
        )
        

@dataclass
class SectorCreateDTO: #no agrego los otros valores porque activo tiene default= true y las fechas se asigna la de cuando se crea solo
    nomb:str
    desc:Optional[str]=None
    es_residentes:bool=False
    jefes_ids: list[int] = field(default_factory=list)

    @staticmethod
    def from_dict(data:dict,jefes_ids: list[int] = None):
        if jefes_ids is not None:
            ids_j=jefes_ids 
        verificar_ids=[int(jef_id) for jef_id in ids_j if str(jef_id).strip().isdigit()] #convierte a entero y ve que no haya lugar vacio
        es_res = data.get("es_residentes") in [True, "true", "True", "on", "1", 1]
        return SectorCreateDTO(
            nomb=data.get('nombre'),
            desc=data.get('descripcion'),
            es_residentes=es_res,
            jefes_ids=verificar_ids
        )

@dataclass
class SectorResponseDTO:
    id:int
    nomb:str
    activo:bool
    es_residentes: bool
    fechaCreacion:str
    fechaUltimaMod:str
    desc:Optional[str] = None

    @staticmethod
    def from_entity(sector) -> SectorResponseDTO:
        return SectorResponseDTO(
            id=sector.sector_id,
            nomb=sector.nombre,
            activo=sector.activo,
            es_residentes=sector.es_residentes,
            fechaCreacion=sector.fechaCreacion.isoformat(),
            fechaUltimaMod=sector.ultimaModificacion.isoformat(),
            desc=sector.descripcion
        )

@dataclass
class SectorUpdateDTO:
    sector_id:int
    nomb:str
    jefes_ids: list[int] = field(default_factory=list)
    activo:bool= True
    es_residentes: bool = False
    desc:Optional[str] = None
    
    @staticmethod
    def from_dict(sector_id:int,data:dict, jefes_ids: list[int] = None) -> SectorUpdateDTO:
        if jefes_ids is not None:
            ids_j=jefes_ids 
        try:
            verificar_ids = [int(str(jef_id).strip()) for jef_id in (ids_j or [])]
        except (ValueError, TypeError):
            raise ValueError("Uno o más identificadores de Jefe de Servicio tienen un formato inválido.")
        activo_val = data.get("activo") in [True, "true", "True", "on", "1", 1]
        es_res = data.get("es_residentes") in [True, "true", "True", "on", "1", 1]
        return SectorUpdateDTO(
            sector_id=sector_id,
            nomb=data.get('nombre'),
            desc=data.get('descripcion'),
            jefes_ids=verificar_ids,
            activo=activo_val,
            es_residentes=es_res
        )

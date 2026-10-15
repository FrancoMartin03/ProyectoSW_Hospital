from dataclasses import dataclass, field


# DTO con el detalle de cada solicitud que forma parte de una autorización.
@dataclass
class SolicitudDetalladaDTO:
    solicitud_id: int = 0
    persona_dni: str = ""
    persona_nombre: str = ""
    menu_nombre: str = ""
    tipo_menu_nombre: str = ""
    condicion: str = ""
    autorizada: bool = False


# DTO que se devuelve después de autorizar o rechazar un pedido.
@dataclass
class AutorizacionDTO:
    resultado: str = ""
    fechahora: str = ""
    nombre_usuario: str = ""
    pedido_id: int = 0
    estado_pedido: str = ""
    total_solicitudes: int = 0
    total_autorizadas: int = 0
    solicitudes_autorizadas: list[SolicitudDetalladaDTO] = field(default_factory=list)


# DTO que se devuelve al consultar el detalle de un pedido.
@dataclass
class PedidoDetalleDTO:
    pedido_id: int = 0
    fecha: str = ""
    sector: str = ""
    estado: str = ""
    solicitudes: list[SolicitudDetalladaDTO] = field(default_factory=list)

from dataclasses import dataclass
from src.core.modelos.pedidos.pedido import Pedido
from src.core.DTOs.solicitud_dto import SolicitudDTO
from src.core.enums.solicitud_enum import EstadoSolicitud

def calcular_totales(solicitudes):
    totales = {}
    for s in solicitudes:
        if s.tipoComida not in totales:
            totales[s.tipoComida] = {}
        totales[s.tipoComida][s.tipoMenu] = totales[s.tipoComida].get(s.tipoMenu, 0) + 1
    return totales

def calcular_totales_autorizados(solicitudes):
    solicitudes_autorizadas = []
    for solicitud in solicitudes:
        if solicitud.estado in (EstadoSolicitud.AUTORIZADA, EstadoSolicitud.ENTREGADA):
            solicitudes_autorizadas.append(SolicitudDTO.from_entity(solicitud))

    return calcular_totales(solicitudes_autorizadas)

@dataclass
class PedidoDTO:
    pedido_id: int
    fecha: str
    usuario_id: int
    sector_id: int
    estado: str
    fechaCreacion: str
    ultimaModificacion: str

    @staticmethod
    def from_entity(pedido: Pedido) -> 'PedidoDTO':
        return PedidoDTO(
            pedido_id=pedido.pedido_id,
            fecha=pedido.Fecha.isoformat(),
            usuario_id=pedido.usuario_id,
            sector_id=pedido.sector_id,
            estado=pedido.estado.value,
            fechaCreacion=pedido.fechaCreacion.isoformat(),
            ultimaModificacion=pedido.ultimaModificacion.isoformat()
        )

@dataclass
class PedidoDetalleDTO:
    pedido: PedidoDTO
    solicitudes: list[SolicitudDTO]
    totales: dict
    totales_autorizados: dict
    motivo_rechazo: str | None

    @staticmethod
    def from_entity(pedido: Pedido) -> 'PedidoDetalleDTO':
        solicitudes = [SolicitudDTO.from_entity(s) for s in sorted(pedido.solicitudes, key=lambda s: s.solicitud_id)]
        totales = calcular_totales(solicitudes)
        totales_autorizados = calcular_totales_autorizados(pedido.solicitudes)
        return PedidoDetalleDTO(
            pedido = PedidoDTO.from_entity(pedido),
            solicitudes = solicitudes,
            totales = totales,
            totales_autorizados = totales_autorizados,
            motivo_rechazo = pedido.motivo_rechazo
        )

@dataclass
class PedidoListadoDTO:
    pedido: PedidoDTO
    totales: dict

    @staticmethod
    def from_entity(pedido: Pedido) -> 'PedidoListadoDTO':
        solicitudes = [SolicitudDTO.from_entity(s) for s in pedido.solicitudes]
        totales = calcular_totales(solicitudes)
        return PedidoListadoDTO(
            pedido = PedidoDTO.from_entity(pedido),
            totales = totales
        )

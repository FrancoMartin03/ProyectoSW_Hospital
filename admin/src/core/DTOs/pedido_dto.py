from dataclasses import dataclass
from src.core.modelos.pedidos.pedido import Pedido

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
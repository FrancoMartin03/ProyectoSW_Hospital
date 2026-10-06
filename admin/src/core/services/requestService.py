from src.core.database import db
from src.core.modelos.pedidos.pedido import Pedido
from src.core.DTOs.pedido_dto import PedidoDTO
from src.core.modelos.pedidos.pedido import EstadoPedido


class RequestService:


    @staticmethod
    def get_paginated_requests(page=1, per_page=25, filters=None):
        """Devuelve lista de pedidos."""
        


    @staticmethod
    def create_request(data):
        """Crea un pedido."""


    @staticmethod
    def get_request_by_id(request_id):
        """Devuelve un pedido por su id, o None si no existe."""
        pedido = db.session.get(Pedido, request_id)
        return PedidoDTO.from_entity(pedido) if pedido else None
        


    @staticmethod
    def update_request(request_id, data):
        """Actualiza un pedido existente."""
        pedido = Pedido.query.get(request_id)
        
        if pedido is None:
            raise ValueError("El pedido no existe")

        if pedido.estado != EstadoPedido.CONFIRMADO:
            raise ValueError("El pedido no puede ser modificado porque no está confirmado.")
        
        id = data.get('id')
        fecha = data.get('fecha')
        usuario_id = data.get('usuario_id')
        sector_id = data.get('sector_id')
        

       

    @staticmethod
    def delete_request(request_id):
        """Elimina un pedido existente."""   

from src.core.database import db
from src.core.modelos.pedidos.pedido import Pedido
from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
from src.core.modelos.solicitudes.menu import Menu
from src.core.modelos.solicitudes.tipoMenu import TipoMenu
from src.core.DTOs.pedido_dto import PedidoDTO
from src.core.modelos.pedidos.pedido import EstadoPedido
from src.core.exceptions import AlreadyAuthorizedError, ForbiddenSectorError
from src.core.enums.tipoComida_enum import TipoComida as TipoComidaEnum
from src.core.enums.tipoMenu_enum import TipoMenuEnum
from datetime import date


from sqlalchemy import select, true
from sqlalchemy.sql import func

class RequestService:


    @staticmethod
    def get_paginated_requests(sector_usuario, page=1, per_page=25, filters=None):
        """Devuelve lista de pedidos."""

        if filters is None:
            filters = {}

        #1. Consulta por todos los pedidos.
        consulta = select(Pedido)

        #2. Filtra por sector del usuario
        consulta = consulta.where(Pedido.sector_id == sector_usuario)

        #3. Filtra por fecha de inicio y fin si es que hay filtro.
        fechainicio = filters.get('fechainicio')
        fechafin = filters.get('fechafin')
        if fechainicio:
            fechainicio = date.fromisoformat(fechainicio)
            consulta = consulta.where(Pedido.Fecha >= fechainicio)
        if fechafin:
            fechafin = date.fromisoformat(fechafin)
            consulta = consulta.where(Pedido.Fecha <= fechafin)

        #4 y 5. Filtra por tipo de comida y menu si es que hay.
        tipo_comida = filters.get('tipo_comida')
        tipo_menu = filters.get('tipo_menu')
        if tipo_comida or tipo_menu: 
            consulta = (
                consulta
                .join(SolicitudComida, SolicitudComida.pedido_id == Pedido.pedido_id)
                .join(Menu, Menu.menu_id == SolicitudComida.menu_id)
                .join(TipoMenu, TipoMenu.tipo_menu_id == SolicitudComida.tipoMenu_id).distinct()
            )
            if tipo_comida:
                if tipo_comida not in [e.value for e in TipoComidaEnum]:
                    raise ValueError("Tipo de comida no válido")
                consulta = consulta.where(Menu.tipoComida == tipo_comida)
            if tipo_menu:
                if tipo_menu not in [e.value for e in TipoMenuEnum]:
                    raise ValueError("Tipo de menu no válido")
                consulta = consulta.where(TipoMenu.tipo== tipo_menu)

        #6. Filtra por estado si es que hay.
        estado = filters.get('estado')
        if estado:
            if estado not in [e.value for e in EstadoPedido]:
                raise ValueError("Estado no válido")
            consulta = consulta.where(Pedido.estado == estado)

        #7. Ordeno por fecha de creación descendente.
        consulta = consulta.order_by(Pedido.fechaCreacion.desc())
        
        #8. Cuento el total para el paginado. 
        total = db.session.scalar(select(func.count()).select_from(consulta.subquery()))

        #9. Limit y offset para el paginado.
        consulta = consulta.limit(per_page).offset((page - 1) * per_page)

        #10. Ejecuto la consulta y devuelvo los resultados.
        pedidos = db.session.scalars(consulta).all()
        
        return [PedidoDTO.from_entity(p) for p in pedidos], total

    @staticmethod
    def create_request(data):
        """Crea un pedido."""
        


    @staticmethod
    def get_request_by_id(request_id, sector_usuario):
        """Devuelve un pedido por su id, o None si no existe."""
        pedido = db.session.get(Pedido, request_id)
        
        if pedido is None:
            return None
       
        if sector_usuario != pedido.sector_id:
            raise ForbiddenSectorError("No tiene permisos para acceder a este pedido")
        
        return PedidoDTO.from_entity(pedido)
        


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
    def delete_request(request_id, sector_usuario):
        """Elimina un pedido existente."""   
        pedido = db.session.get(Pedido, request_id)
        
        if pedido is None:
            return None
        
        if sector_usuario != pedido.sector_id:
            raise ForbiddenSectorError("No tiene permisos para acceder a este pedido")
        
        if pedido.estado != EstadoPedido.CONFIRMADO:
            raise AlreadyAuthorizedError("El pedido ya fue autorizado o rechazado")
        
        for solicitud in pedido.solicitudes:
            db.session.delete(solicitud)
            
        db.session.delete(pedido)
        db.session.commit()
        
        return True
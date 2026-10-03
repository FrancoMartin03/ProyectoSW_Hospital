from core.database import db
from datetime import date
from sqlalchemy import select
from core.modelos.autorizaciones.autorizacion import Autorizacion
from core.modelos.solicitudes.solicitudComida import SolicitudComida
from core.modelos.pedidos.pedido import Pedido
from core.modelos.entregas.entrega import Entrega


class DeliveryService:

    @staticmethod
    def get_paginated_deliveries(page=1, per_page=25, filters=None):
        """Obtiene deliveries aplicando filtros combinados y paginación máx 25"""

    @staticmethod
    def register_delivery(aut_id, user_id, personnel_dni):
        """Crear nueva entrega"""
        nuevaEntrega= Entrega(
            autorizacion_id = aut_id,
            usuario_id = user_id,
            persona_dni = personnel_dni
            )
        db.session.add(nuevaEntrega)
        db.session.commit()

    @staticmethod
    def validate_meal(dni,tipoMenu,tipoComida):
        """Validar SolicitudComida autorizada para X persona. Valido tmb fecha para saber si fue entregada""" #Preguntar lo de la fecha del pedido !!
        stmt= (
             select(Autorizacion)
             .join(Autorizacion.solicitud)
             .join(SolicitudComida.pedido)
             .where(
                 Autorizacion.resultado.is_(True),
                 SolicitudComida.persona_dni == dni,
                 SolicitudComida.menu.tipoComida == tipoComida,
                 SolicitudComida.menu.tipoMenu == tipoMenu,
                 Pedido.Fecha == date.today(),
             )
         )
        autorizacion = db.session.scalar(stmt)
        if autorizacion is None: return 400
        
    
    @staticmethod
    def get_delivery_by_id(delivery_id):
        """Obtener entrega por id"""
        return db.session.get(Entrega,delivery_id)

    @staticmethod
    def update_delivery_status(delivery_id, new_status):
        """Actualizar estado de entrega"""
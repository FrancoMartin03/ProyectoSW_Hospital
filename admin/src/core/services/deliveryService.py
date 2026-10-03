from core.database import db
from datetime import date
from sqlalchemy import select
from core.modelos.autorizaciones.autorizacion import Autorizacion
from core.modelos.solicitudes.solicitudComida import SolicitudComida
from core.modelos.pedidos.pedido import Pedido
from core.modelos.entregas.entrega import Entrega
from core.modelos.solicitudes.menu import Menu
from core.modelos.solicitudes.tipoMenu import TipoMenu
from sqlalchemy.exc import SQLAlchemyError


class DeliveryService:

    @staticmethod
    def get_paginated_deliveries(page=1, per_page=25, filters=None):
        """Obtiene deliveries aplicando filtros combinados y paginación máx 25"""

    @staticmethod
    def register_deliveries(user_id,personas):
        entregas = []
        validaciones = []

        try:
            for persona in personas:
                dni = persona.get("dni")
                tipoComida = persona.get("tipoComida")
                tipoMenu = persona.get("tipoMenu")

                solicitud = DeliveryService.validate_meal(dni,tipoComida,tipoMenu)

                if solicitud is None:
                    raise MealNotAuthorizedError(dni)

                if solicitud.estado:
                    raise MealAlreadyDeliveredError(dni)

                validaciones.append({
                    "dni": dni,
                    "solicitud": solicitud
                    })

            for v in validaciones:
                solicitud = v["solicitud"]

                entrega = Entrega(
                    autorizacion_id = solicitud,
                    usuario_id = user_id,
                    persona_dni = v["dni"]
                )
                db.session.add(entrega)
                solicitud.estado = True # Mal, ver + tarde
                entregas.append(entrega)

            db.session.commit()
            return entregas

        except Exception:
            db.session.rollback()
            raise

    @staticmethod
    def validate_meal(dni,tipoComida,tipoMenu):
        """Validar SolicitudComida autorizada para X persona"""
        stmt= (
             select(SolicitudComida)
             .join(Autorizacion, SolicitudComida.solicitud_id == Autorizacion.solicitud_id)
             .join(SolicitudComida.pedido)
             .join(SolicitudComida.menu)
             .join(SolicitudComida.tipoMenu)
             .where(
                 Autorizacion.resultado.is_(True),
                 SolicitudComida.persona_dni == dni,
                 TipoMenu.tipo == tipoMenu,
                 Menu.tipoComida == tipoComida,
                 Pedido.estado.AUTORIZADO,
                 Pedido.Fecha == date.today(),
             )
         )
        return db.session.scalar(stmt)

    @staticmethod
    def is_delivered(dni,tipoComida,tipoMenu) -> bool:
        """Verificar si una comida fue entregada"""
        stmt = (
            select(SolicitudComida.solicitud_id)
            .join(SolicitudComida.pedido)
            .join(SolicitudComida.menu)
            .join(SolicitudComida.tipoMenu)
            .where(
                   SolicitudComida.persona_dni == dni,
                   SolicitudComida.estado.is_(True),
                   TipoMenu.tipo == tipoMenu,
                   Menu.tipoComida == tipoComida,
                   Pedido.Fecha == date.today(),
                   )
        )

        return db.session.scalar(stmt) is not None
    
    @staticmethod
    def get_delivery_by_id(delivery_id):
        """Obtener entrega por id"""
        return db.session.get(Entrega,delivery_id)

#Comida no autorizada
class MealNotAuthorizedError(Exception):
    def __init__(self, dni):
        self.dni = dni

#Comida ya entregada
class MealAlreadyDeliveredError(Exception):
    def __init__(self, dni):
        self.dni = dni
from src.core.modelos.personas.persona import Persona
from src.core.database import db
from datetime import date
from sqlalchemy import select
from src.core.enums.pedido_enum import EstadoPedido
from src.core.enums.tipoMenu_enum import TipoMenuEnum
from src.core.enums.tipoComida_enum import TipoComida
from src.core.modelos.autorizaciones.autorizacion import Autorizacion
from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
from src.core.modelos.pedidos.pedido import Pedido
from src.core.modelos.entregas.entrega import Entrega
from src.core.modelos.solicitudes.menu import Menu
from src.core.modelos.solicitudes.tipoMenu import TipoMenu


class DeliveryService:

    @staticmethod
    def get_paginated_deliveries(page=1, per_page=25, filters=None):
        """Obtiene deliveries aplicando filtros combinados y paginación máx 25"""
        stmt = (
            select(SolicitudComida)
            .join(SolicitudComida.autorizacion)
            .join(Entrega, Entrega.autorizacion_id == SolicitudComida.autorizacion_id)
            .join(Persona, Entrega.persona_dni == Persona.dni )
            .where(
                SolicitudComida.estado.is_(True),
            )
        )
        return db.session.scalars(stmt).all()

    @staticmethod
    def register_deliveries(user_id,registro_dto):
        entregas = []
        validaciones = []
        solicitudes_procesadas = set()

        try:
            for persona in registro_dto.personas:
                dni = persona.dni
                try:
                    tipoComida = TipoComida(persona.tipoComida)
                    tipoMenu = TipoMenuEnum(persona.tipoMenu)
                except (ValueError, TypeError):
                    raise InvalidMealTypeError(dni)

                solicitud = DeliveryService.validate_meal(dni,tipoComida,tipoMenu)

                if solicitud is None:
                    raise MealNotAuthorizedError(dni)

                if solicitud.solicitud_id in solicitudes_procesadas:
                    raise MealAlreadyDeliveredError(dni)

                if solicitud.estado:
                    raise MealAlreadyDeliveredError(dni)

                solicitudes_procesadas.add(solicitud.solicitud_id)

                validaciones.append({
                    "dni": dni,
                    "solicitud": solicitud
                    })

            for v in validaciones:
                solicitud = v["solicitud"]

                entrega = Entrega(
                    autorizacion_id = solicitud.autorizacion_id,
                    usuario_id = user_id,
                    persona_dni = v["dni"]
                )
                db.session.add(entrega)
                solicitud.estado = True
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
             .join(SolicitudComida.autorizacion)
             .join(SolicitudComida.pedido)
             .join(SolicitudComida.menu)
             .join(SolicitudComida.tipoMenu)
             .where(
                 Autorizacion.resultado.is_(True),
                 SolicitudComida.persona_dni == dni,
                 TipoMenu.tipo == tipoMenu,
                 Menu.tipoComida == tipoComida,
                 Pedido.estado == EstadoPedido.AUTORIZADO,
                 Pedido.Fecha == date.today(),
             )
         )
        return db.session.scalar(stmt)
    
    @staticmethod
    def get_delivery_by_id(delivery_id):
        """Obtener entrega por id"""
        return db.session.get(Entrega,delivery_id)

# Comida no autorizada
class MealNotAuthorizedError(Exception):
    def __init__(self, dni):
        self.dni = dni

# Comida ya entregada
class MealAlreadyDeliveredError(Exception):
    def __init__(self, dni):
        self.dni = dni

# Tipo de comida inválido
class InvalidMealTypeError(Exception):
    def __init__(self, dni):
        self.dni = dni
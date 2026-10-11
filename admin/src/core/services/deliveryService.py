import math

from src.core.database import db
from datetime import date
from sqlalchemy import func, select
from sqlalchemy.orm import joinedload
from src.core.enums.pedido_enum import EstadoPedido
from src.core.enums.tipoMenu_enum import TipoMenuEnum
from src.core.enums.tipoComida_enum import TipoComida
from src.core.modelos.autorizaciones.autorizacion import Autorizacion
from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
from src.core.modelos.pedidos.pedido import Pedido
from src.core.modelos.entregas.entrega import Entrega
from src.core.modelos.solicitudes.menu import Menu
from src.core.modelos.solicitudes.tipoMenu import TipoMenu
from src.core.DTOs.delivery_dto import EntregaListadoDTO
from src.core.modelos.sectores.sector import Sector


class DeliveryService:

    @staticmethod
    def get_paginated_deliveries(page=1, per_page=25, filters=None):
        """Obtiene las entregas registradas con filtros y paginación."""
        filters = filters or {}
        if page < 1 or per_page < 1:
            raise ValueError("La página y el tamaño de página deben ser mayores que cero.")

        stmt = (
            select(Entrega)
            .join(Entrega.autorizacion)
            .join(Autorizacion.pedido)
            .join(Pedido.sector)
        )

        fecha_desde = filters.get("fecha_desde")
        fecha_hasta = filters.get("fecha_hasta")
        try:
            if fecha_desde:
                stmt = stmt.where(Pedido.Fecha >= date.fromisoformat(fecha_desde))
            if fecha_hasta:
                stmt = stmt.where(Pedido.Fecha <= date.fromisoformat(fecha_hasta))
        except ValueError as error:
            raise ValueError("Las fechas deben tener el formato AAAA-MM-DD.") from error

        if fecha_desde and fecha_hasta and fecha_desde > fecha_hasta:
            raise ValueError("La fecha inicial no puede ser posterior a la fecha final.")

        if filters.get("sector"):
            stmt = stmt.where(Sector.sector_id == filters["sector"])

        total = db.session.scalar(
            select(func.count()).select_from(stmt.order_by(None).subquery())
        ) or 0
        items = db.session.scalars(
            stmt.options(
                joinedload(Entrega.persona),
                joinedload(Entrega.usuario),
                joinedload(Entrega.autorizacion)
                .joinedload(Autorizacion.pedido)
                .joinedload(Pedido.sector),
            )
            .order_by(Entrega.fechahora.desc(), Entrega.entrega_id.desc())
            .offset((page - 1) * per_page)
            .limit(per_page)
        ).all()

        entregas_dto = [
            EntregaListadoDTO(
                entrega_id=entrega.entrega_id,
                persona_dni=entrega.persona.dni,
                persona_nombre=entrega.persona.nombreCompleto,
                usuario_nombre=entrega.usuario.nombreCompleto,
                fecha_pedido=entrega.autorizacion.pedido.Fecha.isoformat(),
                fechahora=entrega.fechahora.isoformat(),
                sector=entrega.autorizacion.pedido.sector.nombre,
            )
            for entrega in items
        ]
        total_pages = math.ceil(total / per_page) if total > 0 else 1
        
        return {
            "total": total,
            "pages": total_pages,
            "current_page": page,
            "deliveries": entregas_dto
        }

    @staticmethod
    def get_delivery_sectors():
        """Devuelve todos los sectores para el filtro del listado de entregas."""
        stmt = select(Sector).order_by(Sector.nombre.asc())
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
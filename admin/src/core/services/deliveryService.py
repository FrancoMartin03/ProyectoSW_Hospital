import math
import re
import unicodedata
from src.core.database import db
from datetime import date
from sqlalchemy import case, func, or_, select
from sqlalchemy.orm import joinedload
from src.core.enums.pedido_enum import EstadoPedido
from src.core.enums.solicitud_enum import EstadoSolicitud
from src.core.enums.tipoComida_enum import TipoComida
from src.core.modelos.autorizaciones.autorizacion import Autorizacion
from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
from src.core.modelos.pedidos.pedido import Pedido
from src.core.modelos.entregas.entrega import Entrega
from src.core.modelos.personas.persona import Persona
from src.core.modelos.solicitudes.menu import Menu
from src.core.modelos.solicitudes.tipoMenu import TipoMenu
from src.core.DTOs.delivery_dto import (
    EntregaDetalleDTO,
    EntregaListadoDTO,
    ResponsableEntregaDTO,
)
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

        tipo_comida = filters.get("tipo_comida")
        if tipo_comida:
            if tipo_comida not in {tipo.value for tipo in TipoComida}:
                raise ValueError("El tipo de comida seleccionado no es válido.")
            stmt = stmt.where(
                Entrega.solicitud.has(
                    SolicitudComida.menu.has(
                        Menu.tipoComida == TipoComida(tipo_comida)
                    )
                )
            )

        total = db.session.scalar(
            select(func.count()).select_from(stmt.order_by(None).subquery())
        ) or 0
        items = db.session.scalars(
            stmt.options(
                joinedload(Entrega.responsable),
                joinedload(Entrega.solicitud).joinedload(SolicitudComida.menu),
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
                fecha_retiro=entrega.autorizacion.pedido.Fecha.isoformat(),
                sector=entrega.autorizacion.pedido.sector.nombre,
                tipo_comida=(
                    entrega.solicitud.menu.tipoComida.value
                    if entrega.solicitud is not None else None
                ),
                responsable_dni=entrega.responsable_dni,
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
    def get_delivery_summary(filters=None):
        """Cuenta solicitudes autorizadas y entregadas por comida y tipo de menú."""
        filters = filters or {}
        fecha = filters.get("fecha")
        tipo_comida = filters.get("tipo_comida")
        sector_id = filters.get("sector")
        if sector_id == "":
            sector_id = None

        if fecha:
            try:
                fecha = date.fromisoformat(fecha)
            except (TypeError, ValueError) as error:
                raise ValueError("La fecha debe tener el formato AAAA-MM-DD.") from error

        if tipo_comida:
            try:
                tipo_comida = TipoComida(tipo_comida)
            except (TypeError, ValueError) as error:
                raise ValueError("El tipo de comida seleccionado no es válido.") from error

        if sector_id not in (None, ""):
            try:
                sector_id = int(sector_id)
            except (TypeError, ValueError) as error:
                raise ValueError("El sector seleccionado no es válido.") from error

        estados_autorizados = [
            EstadoSolicitud.AUTORIZADA,
            EstadoSolicitud.ENTREGADA,
        ]
        estado_entregada = or_(
            SolicitudComida.estado == EstadoSolicitud.ENTREGADA,
            Entrega.entrega_id.is_not(None),
        )
        total_autorizados = func.count(
            func.distinct(
                case(
                    (SolicitudComida.estado.in_(estados_autorizados), SolicitudComida.solicitud_id),
                    else_=None,
                )
            )
        ).label("total_autorizados")
        total_entregados = func.count(
            func.distinct(
                case(
                    (estado_entregada, SolicitudComida.solicitud_id),
                    else_=None,
                )
            )
        ).label("total_entregados")

        stmt = (
            select(
                Menu.tipoComida,
                TipoMenu.tipo,
                total_autorizados,
                total_entregados,
            )
            .select_from(SolicitudComida)
            .join(Pedido, SolicitudComida.pedido_id == Pedido.pedido_id)
            .join(Menu, SolicitudComida.menu_id == Menu.menu_id)
            .join(TipoMenu, SolicitudComida.tipoMenu_id == TipoMenu.tipo_menu_id)
            .outerjoin(Entrega, Entrega.solicitud_id == SolicitudComida.solicitud_id)
            .where(SolicitudComida.estado.in_(estados_autorizados))
        )

        if fecha:
            stmt = stmt.where(Pedido.Fecha == fecha)
        if tipo_comida:
            stmt = stmt.where(Menu.tipoComida == tipo_comida)
        if sector_id is not None:
            stmt = stmt.where(Pedido.sector_id == sector_id)

        stmt = stmt.group_by(Menu.tipoComida, TipoMenu.tipo).order_by(
            Menu.tipoComida,
            TipoMenu.tipo,
        )

        return [
            {
                "tipo_comida": tipo_comida.value,
                "tipo_menu": tipo_menu.value,
                "total_autorizados": total_autorizados,
                "total_entregados": total_entregados,
            }
            for tipo_comida, tipo_menu, total_autorizados, total_entregados
            in db.session.execute(stmt)
        ]

    @staticmethod
    def get_delivery_detail(delivery_id):
        """Obtiene el detalle de una entrega, o None si no existe."""
        stmt = (
            select(Entrega)
            .options(
                joinedload(Entrega.persona),
                joinedload(Entrega.responsable),
                joinedload(Entrega.autorizacion)
                .joinedload(Autorizacion.pedido)
                .joinedload(Pedido.sector),
            )
            .where(Entrega.entrega_id == delivery_id)
        )
        entrega = db.session.scalar(stmt)
        if entrega is None:
            return None

        autorizacion = entrega.autorizacion
        pedido = autorizacion.pedido
        return EntregaDetalleDTO(
            fecha_hora_entrega=entrega.fechahora.isoformat(),
            persona_dni=entrega.persona.dni,
            persona_nombre=entrega.persona.nombreCompleto,
            responsable_dni=entrega.responsable_dni,
            responsable_nombre=(
                " ".join(
                    value
                    for value in (
                        entrega.responsable_nombre,
                        entrega.responsable_apellido,
                    )
                    if value
                )
                if entrega.responsable_nombre is not None
                else (
                    entrega.responsable.nombreCompleto
                    if entrega.responsable is not None else None
                )
            ),
            sector_nombre=pedido.sector.nombre,
        )

    @staticmethod
    def register_deliveries(user_id, registro_dto):
        entregas = []
        validaciones = []
        solicitudes_procesadas = set()

        try:
            included_people = set()
            for persona in registro_dto.personas:
                dni = persona.person_id
                if not isinstance(dni, str) or re.fullmatch(r"[0-9]{7,8}", dni) is None:
                    raise InvalidPersonDNIError(dni)

                included_people.add(dni)

            if len(included_people) == 1:
                responsable_dni = next(iter(included_people))
                responsable_nombre = None
                responsable_apellido = None
            else:
                (
                    responsable_dni,
                    responsable_nombre,
                    responsable_apellido,
                ) = DeliveryService._resolve_responsible(
                    registro_dto.responsable,
                    included_people,
                )

            for persona in registro_dto.personas:
                dni = persona.person_id
                try:
                    tipo_comida = TipoComida(persona.tipo_comida)
                except (ValueError, TypeError):
                    raise InvalidMealTypeError(dni)

                solicitud = DeliveryService.validate_meal(dni, tipo_comida)

                if solicitud is None:
                    raise MealNotAuthorizedError(dni)

                if solicitud.estado == EstadoSolicitud.ENTREGADA:
                    raise MealAlreadyDeliveredError(dni, tipo_comida)

                if solicitud.solicitud_id in solicitudes_procesadas:
                    raise MealAlreadyDeliveredError(dni, tipo_comida)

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
                    persona_dni = v["dni"],
                    responsable_dni = responsable_dni,
                    responsable_nombre = responsable_nombre,
                    responsable_apellido = responsable_apellido,
                    solicitud_id = solicitud.solicitud_id,
                )
                db.session.add(entrega)
                solicitud.estado = EstadoSolicitud.ENTREGADA
                entregas.append(entrega)

            db.session.commit()
            return entregas

        except Exception:
            db.session.rollback()
            raise

    @staticmethod
    def _resolve_responsible(responsable, included_people):
        if not isinstance(responsable, ResponsableEntregaDTO):
            raise InvalidResponsibleError(
                "El responsable es obligatorio cuando se incluyen varias personas."
            )

        if responsable.person_id is not None:
            if any(
                value is not None
                for value in (responsable.dni, responsable.nombre, responsable.apellido)
            ):
                raise InvalidResponsibleError(
                    "Elegí una persona incluida o ingresá los datos de un tercero."
                )
            if (
                not isinstance(responsable.person_id, str)
                or responsable.person_id not in included_people
            ):
                raise InvalidResponsibleError(
                    "El responsable seleccionado debe estar incluido en la entrega."
                )
            return responsable.person_id, None, None

        dni = responsable.dni
        if not isinstance(dni, str) or re.fullmatch(r"[0-9]{7,8}", dni) is None:
            raise InvalidResponsibleError(
                "El DNI del responsable tercero debe tener 7 u 8 dígitos."
            )
        if db.session.get(Persona, dni) is not None:
            raise InvalidResponsibleError(
                "El responsable tercero debe ser una persona no registrada."
            )

        nombre = DeliveryService._normalize_responsible_name(responsable.nombre)
        apellido = DeliveryService._normalize_responsible_name(responsable.apellido)
        return dni, nombre, apellido

    @staticmethod
    def _normalize_responsible_name(value):
        if not isinstance(value, str):
            raise InvalidResponsibleError(
                "El nombre y el apellido del responsable tercero son obligatorios."
            )

        normalized = unicodedata.normalize("NFC", value.strip(" "))
        if (
            not normalized
            or len(normalized) > 100
            or any(character != " " and not character.isalpha() for character in normalized)
        ):
            raise InvalidResponsibleError(
                "El nombre y el apellido solo pueden contener letras y espacios "
                "(máximo 100 caracteres)."
            )
        return " ".join(normalized.split())

    @staticmethod
    def validate_meal(dni, tipo_comida):
        """Validar SolicitudComida autorizada para X persona"""
        stmt = (
             select(SolicitudComida)
             .join(SolicitudComida.pedido)
             .join(SolicitudComida.menu)
             .where(
                 SolicitudComida.estado.in_([EstadoSolicitud.AUTORIZADA, EstadoSolicitud.ENTREGADA]),
                 SolicitudComida.persona_dni == dni,
                 Menu.tipoComida == tipo_comida,
                 Pedido.estado == EstadoPedido.AUTORIZADO,
                 Pedido.Fecha == date.today(),
             )
         )
        solicitudes = db.session.scalars(stmt).all()
        if len(solicitudes) > 1:
            raise AmbiguousAuthorizedMealError(dni)
        return solicitudes[0] if solicitudes else None
    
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
    def __init__(self, dni, tipo_comida=None):
        self.dni = dni
        self.tipo_comida = tipo_comida

# Tipo de comida inválido
class InvalidMealTypeError(Exception):
    def __init__(self, dni):
        self.dni = dni

class InvalidPersonDNIError(Exception):
    def __init__(self, dni):
        self.dni = dni

class AmbiguousAuthorizedMealError(Exception):
    def __init__(self, dni):
        self.dni = dni
        super().__init__(
            f"Hay más de una solicitud autorizada de la comida indicada para el DNI {dni}."
        )

class InvalidResponsibleError(Exception):
    def __init__(self, message):
        super().__init__(message)
from datetime import date, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import joinedload, selectinload

from src.core.database import db
from src.core.enums.pedido_enum import EstadoPedido
from src.core.enums.tipoComida_enum import TipoComida
from src.core.modelos.autorizaciones.autorizacion import Autorizacion
from src.core.modelos.pedidos.pedido import Pedido
from src.core.modelos.sectores.sector import Sector
from src.core.modelos.solicitudes.menu import Menu
from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
from src.core.modelos.solicitudes.tipoMenu import TipoMenu


class AuthorizationService:

    @staticmethod
    def get_paginated_requests(page=1, per_page=25, filters=None):
        """Devuelve pedidos paginados y aplica los filtros recibidos."""
        page = max(page or 1, 1)
        per_page = min(max(per_page or 25, 1), 100)
        filters = filters or {}
        conditions = []

        if filters.get("fecha_desde"):
            # append lo usamos para no tener que hacer un if else gigante, si no hay fecha_desde no hace nada
            conditions.append(Pedido.Fecha >= date.fromisoformat(filters["fecha_desde"]))
        if filters.get("fecha_hasta"):
            conditions.append(Pedido.Fecha <= date.fromisoformat(filters["fecha_hasta"]))

        # Filtrado por sector, estado, tipo de comida y tipo de menú
        sector = (filters.get("sector") or "").strip()
        if sector:
            conditions.append(Pedido.sector.has(Sector.nombre.ilike(f"%{sector}%")))

        estado = (filters.get("estado") or "").strip().upper()
        if estado:
            try:
                #si el estado no es CONFIRMADO, AUTORIZADO o RECHAZADO, va a tirar un KeyError y lo capturamos para devolver un ValueError
                conditions.append(Pedido.estado == EstadoPedido[estado])
            except KeyError as exc:
                raise ValueError("Estado inválido. Usá CONFIRMADO, AUTORIZADO o RECHAZADO.") from exc

        tipo_comida = (filters.get("tipo_comida") or "").strip()
        if tipo_comida:
            try:
                #si el tipo de comida no es uno de los valores del enum TipoComida, va a tirar un KeyError y lo capturamos para devolver un ValueError
                comida = TipoComida[tipo_comida.upper()]
            except KeyError:
                comida = next((item for item in TipoComida if item.value.casefold() == tipo_comida.casefold()), None)
            if comida is None:
                raise ValueError("Tipo de comida inválido.")
            conditions.append(Pedido.solicitudes.any(SolicitudComida.menu.has(Menu.tipoComida == comida)))

        tipo_menu = (filters.get("tipo_menu") or "").strip()
        if tipo_menu:
            # Filtrado por tipo de menú usando ilike para que sea case-insensitive y pueda buscar coincidencias parciales
            conditions.append(
                Pedido.solicitudes.any(
                    SolicitudComida.tipoMenu.has(TipoMenu.tipo.ilike(f"%{tipo_menu}%"))
                )
            )

        # Contamos el total de pedidos que cumplen con los filtros y obtenemos los pedidos paginados
        total = db.session.scalar(
            select(func.count()).select_from(Pedido).where(*conditions)
        ) or 0 # Si no hay pedidos que cumplan con los filtros, total será None, así que lo convertimos a 0

        # Obtenemos los pedidos con sus relaciones necesarias para mostrar en la vista, aplicando los filtros y la paginación
        pedidos = db.session.scalars(
            select(Pedido)
            .options(joinedload(Pedido.sector), selectinload(Pedido.solicitudes))
            .where(*conditions)
            .order_by(Pedido.Fecha.desc(), Pedido.pedido_id.desc())
            .offset((page - 1) * per_page)
            .limit(per_page)
        ).all()

        # para cada pedido, calculamos el total de solicitudes y el total de solicitudes autorizadas
        for pedido in pedidos:
            pedido.total_solicitudes = len(pedido.solicitudes)
            pedido.total_autorizadas = sum(
                solicitud.autorizacion_id is not None for solicitud in pedido.solicitudes
            )

        return {
            "authorizations": pedidos,
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total": total,
                "total_pages": (total + per_page - 1) // per_page,
            },
        }

    @staticmethod
    def get_request_detail(request_id: int):
        return db.session.scalar(
            select(Pedido)
            .options(
                joinedload(Pedido.sector),
                selectinload(Pedido.solicitudes).joinedload(SolicitudComida.persona),
                selectinload(Pedido.solicitudes).joinedload(SolicitudComida.menu),
                selectinload(Pedido.solicitudes).joinedload(SolicitudComida.tipoMenu),
            )
            .where(Pedido.pedido_id == request_id)
        )

    @staticmethod
    def authorize_request(request_id: int, user_id: int, decisions: list[dict]):
        pedido = AuthorizationService.get_request_detail(request_id)
        AuthorizationService.validate_request_status(pedido)
        solicitudes = list(pedido.solicitudes)
        if not solicitudes:
            raise ValueError("El pedido no tiene solicitudes para autorizar.")
        AuthorizationService.validate_decisions(solicitudes, decisions)

        autorizacion = Autorizacion(
            resultado=any(decision["autorizada"] for decision in decisions),
            fechahora=datetime.now(),
            usuario_id=user_id,
            pedido_id=request_id,
        )
        autorizadas = AuthorizationService.apply_decisions(solicitudes, decisions, autorizacion)
        AuthorizationService.update_request(pedido, autorizacion, autorizadas)
        try:
            db.session.add(autorizacion)
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
        return AuthorizationService.build_authorization_dto(autorizacion, pedido, autorizadas, solicitudes)

    @staticmethod
    def reject_request(request_id: int, user_id: int, decisions: list[dict] | None = None):
        pedido = AuthorizationService.get_request_detail(request_id)
        AuthorizationService.validate_request_status(pedido)
        solicitudes = list(pedido.solicitudes)
        if decisions is None:
            decisions = [{"solicitud_id": item.solicitud_id, "autorizada": False} for item in solicitudes]
        AuthorizationService.validate_decisions(solicitudes, decisions)

        autorizacion = Autorizacion(
            resultado=False,
            fechahora=datetime.now(),
            usuario_id=user_id,
            pedido_id=request_id,
        )
        autorizadas = AuthorizationService.apply_decisions(solicitudes, decisions, autorizacion)
        AuthorizationService.update_request(pedido, autorizacion, autorizadas)
        try:
            db.session.add(autorizacion)
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
        return AuthorizationService.build_authorization_dto(autorizacion, pedido, autorizadas, solicitudes)

    @staticmethod
    def validate_request_status(pedido: Pedido | None):
        if pedido is None:
            raise ValueError("Pedido no encontrado.")
        if pedido.estado != EstadoPedido.CONFIRMADO:
            raise ValueError("El pedido no está en estado CONFIRMADO.")

    @staticmethod
    def validate_decisions(solicitudes: list[SolicitudComida], decisions: list[dict]):
        if not isinstance(decisions, list):
            raise ValueError("Se requiere una decisión para cada solicitud del pedido.")
        ids_solicitudes = {solicitud.solicitud_id for solicitud in solicitudes}
        if not ids_solicitudes and not decisions:
            return
        if not decisions:
            raise ValueError("Se requiere una decisión para cada solicitud del pedido.")
        decisiones_por_id = {}
        for decision in decisions:
            if not isinstance(decision, dict) or "solicitud_id" not in decision or "autorizada" not in decision:
                raise ValueError("Cada decisión debe incluir solicitud_id y autorizada.")
            solicitud_id = decision["solicitud_id"]
            if solicitud_id not in ids_solicitudes:
                raise ValueError(f"La solicitud {solicitud_id} no pertenece al pedido.")
            if not isinstance(decision["autorizada"], bool):
                raise ValueError("El campo autorizada debe ser true o false.")
            decisiones_por_id[solicitud_id] = decision["autorizada"]
        if set(decisiones_por_id) != ids_solicitudes:
            raise ValueError("Se requiere una decisión para cada solicitud del pedido.")

    @staticmethod
    def apply_decisions(solicitudes, decisions, autorizacion):
        decisiones = {item["solicitud_id"]: item["autorizada"] for item in decisions}
        autorizadas = []
        for solicitud in solicitudes:
            if decisiones[solicitud.solicitud_id]:
                solicitud.autorizacion = autorizacion
                autorizadas.append(solicitud)
            else:
                solicitud.autorizacion = None
        return autorizadas

    @staticmethod
    def update_request(pedido, autorizacion, autorizadas):
        aprobado = bool(autorizadas)
        pedido.estado = EstadoPedido.AUTORIZADO if aprobado else EstadoPedido.RECHAZADO
        autorizacion.resultado = aprobado

    @staticmethod
    def build_authorization_dto(autorizacion, pedido, autorizadas, solicitudes):
        from src.core.DTOs.authorization_dto import AutorizacionDTO, SolicitudDetalladaDTO

        dto = AutorizacionDTO()
        dto.resultado = "Autorizado" if autorizacion.resultado else "Rechazado"
        dto.fechahora = autorizacion.fechahora.strftime("%Y-%m-%d %H:%M:%S")
        dto.nombre_usuario = autorizacion.usuario.nombreCompleto
        dto.pedido_id = pedido.pedido_id
        dto.estado_pedido = pedido.estado.value
        dto.total_solicitudes = len(solicitudes)
        dto.total_autorizadas = len(autorizadas)
        dto.solicitudes_autorizadas = [
            SolicitudDetalladaDTO(
                solicitud_id=solicitud.solicitud_id,
                persona_dni=solicitud.persona.dni,
                persona_nombre=solicitud.persona.nombreCompleto,
                menu_nombre=solicitud.menu.tipoComida.value,
                tipo_menu_nombre=solicitud.tipoMenu.tipo,
                condicion=solicitud.condicion.value,
                autorizada=True,
            )
            for solicitud in autorizadas
        ]
        return dto

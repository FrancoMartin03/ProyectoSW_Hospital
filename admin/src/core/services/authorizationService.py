"""Lógica del Módulo de Autorización: listado, detalle, autorización, rechazo y almuerzos de residentes."""
import logging
from datetime import date, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload, selectinload

from src.core.database import db
from src.core.enums.pedido_enum import EstadoPedido
from src.core.enums.tipoComida_enum import TipoComida
from src.core.excepciones.excepciones import ConflictError, NotFoundError, ValidationError
from src.core.modelos.autorizaciones.autorizacion import Autorizacion
from src.core.modelos.autorizaciones.historialAutorizacion import HistorialAutorizacion
from src.core.modelos.entregas.entrega import Entrega
from src.core.modelos.pedidos.pedido import Pedido
from src.core.modelos.personas.persona import Persona
from src.core.modelos.personas.tipoPersona import TipoPersona
from src.core.modelos.sectores.sector import Sector
from src.core.modelos.solicitudes.menu import Menu
from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
from src.core.modelos.solicitudes.tipoMenu import TipoMenu
from src.core.enums.solicitud_enum import CondicionSolicitud, EstadoSolicitud
from src.core.services.mealAssignmentService import MealAssignmentService
from src.core.services.requestService import RequestService
from src.core.utils.time import now_local, today_local
from src.core.validators.authorization_validator import (
    MAX_POR_PAGINA, validar_decisiones, validar_generacion_residentes, validar_rechazo,
)

logger = logging.getLogger(__name__)

# Motivos por los que un pedido queda en solo lectura (ver evaluate_editability).
MOTIVO_DIA_ANTERIOR = "dia_anterior"
MOTIVO_RECHAZADO = "rechazado"
MOTIVO_ENTREGAS = "entregas_registradas"
# Solo para el rechazo: un pedido autorizado es editable, pero se corrige en lugar de rechazarse.
MOTIVO_AUTORIZADO = "autorizado"

MENSAJES_BLOQUEO = {
    MOTIVO_DIA_ANTERIOR: "El pedido es de un día anterior y no se puede modificar.",
    MOTIVO_RECHAZADO: "El pedido está rechazado y no se puede autorizar.",
    MOTIVO_ENTREGAS: "El pedido tiene comidas entregadas y no se puede corregir.",
    MOTIVO_AUTORIZADO: "El pedido ya está autorizado. Para dejarlo sin efecto, corregí la autorización marcando las solicitudes como no autorizadas.",
}

# Valores de HistorialAutorizacion.operacion.
OPERACION_AUTORIZACION = "AUTORIZACION"
OPERACION_CORRECCION = "CORRECCION"
OPERACION_RECHAZO = "RECHAZO"
OPERACION_RESIDENTES = "RESIDENTES"

# Motivos por los que no se genera el almuerzo de un residente en una fecha.
OMISION_EXCLUIDO = "excluido"
OMISION_YA_GENERADO = "ya_generado"
OMISION_YA_ASIGNADO = "ya_asignado"
OMISION_PEDIDO_RECHAZADO = "pedido_rechazado"

# Valor de TipoPersona.TipoPersona de los residentes (el mismo que usa requestService).
TIPO_RESIDENTE = "Residente"

# Una solicitud entregada también fue autorizada: las dos cuentan como autorizadas.
ESTADOS_AUTORIZADOS = (EstadoSolicitud.AUTORIZADA, EstadoSolicitud.ENTREGADA)

# Orden de las comidas en el día (el del enum), para ordenar las solicitudes del detalle.
ORDEN_COMIDAS = {comida: posicion for posicion, comida in enumerate(TipoComida)}


class AuthorizationService:

# El controlador para autorizar solicitudes debería validar como mínimo:

# Que el cuerpo sea JSON.
# Que decisions sea una lista.
# Que cada elemento sea un objeto.
# Que tenga solicitud_id.
# Que tenga cantidad_autorizada.
# Que cantidad_autorizada sea un entero mayor o igual a cero.
# Que autorizada sea booleano, si se mantiene ese campo.
# Que no haya solicitudes repetidas en la misma petición.
# La validación detallada de pertenencia al pedido debe permanecer en el servicio, no únicamente en el controlador.

    ############################## Operaciones de autorización ##############################
    # Una función por operación: las usan las vistas Jinja y la API.
    # Lanzan excepciones de src.core.excepciones (nunca ValueError).

    @staticmethod
    def evaluate_editability(pedido: Pedido, hay_entregas: bool, hoy: date | None = None) -> dict:
        """Calcula qué acciones permite un pedido según su fecha, su estado y sus entregas.

        Es la única fuente de verdad de estas reglas: la usan el detalle (permisos_ui) y
        las operaciones de autorizar, corregir y rechazar (409 si no se puede).
        Se evalúa en orden y gana el primer motivo que aplica:
        día anterior, rechazado, entregas registradas. Si ninguno aplica, el pedido es editable:
        CONFIRMADO se puede autorizar o rechazar; AUTORIZADO solo se puede corregir
        (se "rechaza" corrigiendo todo a no autorizado).
        """
        hoy = hoy or today_local()

        motivo = None
        if pedido.Fecha < hoy:
            motivo = MOTIVO_DIA_ANTERIOR
        elif pedido.estado == EstadoPedido.RECHAZADO:
            motivo = MOTIVO_RECHAZADO
        elif hay_entregas:
            motivo = MOTIVO_ENTREGAS

        if motivo:
            return {"puede_autorizar": False, "puede_rechazar": False,
                    "solo_lectura": True, "motivo_bloqueo": motivo}

        return {
            "puede_autorizar": True,
            "puede_rechazar": pedido.estado == EstadoPedido.CONFIRMADO,
            "solo_lectura": False,
            "motivo_bloqueo": None,
        }

    @staticmethod
    def calculate_totals(pedido_ids: list[int], filtros: dict | None = None) -> dict[int, dict]:
        """Devuelve, por pedido, los totales pedidos y autorizados por comida y tipo de menú.

        Una sola consulta con GROUP BY para todos los pedidos. Si filtros trae tipo_comida,
        tipo_menu o condicion, solo se cuentan las solicitudes que los cumplen.
        El tipo de menú es el de la solicitud (el que quedó guardado al pedir), no el del menú.
        """
        resultado = {
            pedido_id: {"pedidas": _empty_totals(), "autorizadas": _empty_totals()}
            for pedido_id in pedido_ids
        }
        if not pedido_ids:
            return resultado

        consulta = (
            select(
                SolicitudComida.pedido_id,
                Menu.tipoComida,
                TipoMenu.tipo,
                SolicitudComida.condicion,
                func.count().label("pedidas"),
                func.count().filter(SolicitudComida.estado.in_(ESTADOS_AUTORIZADOS)).label("autorizadas"),
            )
            .join(Menu, Menu.menu_id == SolicitudComida.menu_id)
            .join(TipoMenu, TipoMenu.tipo_menu_id == SolicitudComida.tipoMenu_id)
            .where(SolicitudComida.pedido_id.in_(pedido_ids),
                   *_meal_request_conditions(filtros or {}))
            .group_by(SolicitudComida.pedido_id, Menu.tipoComida, TipoMenu.tipo, SolicitudComida.condicion)
            # Los enums de PostgreSQL se ordenan como se declararon: Desayuno..Cena, General..Celiaco.
            .order_by(SolicitudComida.pedido_id, Menu.tipoComida, TipoMenu.tipo)
        )

        # Las cuentas ya vienen hechas por la base; acá solo se arma la forma del resultado.
        for fila in db.session.execute(consulta):
            for bloque, cantidad in (("pedidas", fila.pedidas), ("autorizadas", fila.autorizadas)):
                if not cantidad:  # en autorizadas no aparecen las combinaciones con 0
                    continue
                totales = resultado[fila.pedido_id][bloque]
                totales["total"] += cantidad
                totales[_condition_key(fila.condicion)] += cantidad
                por_menu = totales["por_comida"].setdefault(fila.tipoComida.value, {})
                por_menu[fila.tipo.value] = por_menu.get(fila.tipo.value, 0) + cantidad

        return resultado

    @staticmethod
    def get_paginated_requests(page=1, per_page=25, filters=None) -> dict:
        """Lista pedidos con filtros, paginación y totales.

        Recibe los datos ya validados por validar_filtros_listado. Hace tres consultas en total,
        sin importar cuántos pedidos haya en la página: contar, traer la página y los totales.
        """
        filtros = filters or {}
        page = page or 1
        per_page = per_page or MAX_POR_PAGINA

        condiciones = []
        if filtros.get("fecha_desde"):
            condiciones.append(Pedido.Fecha >= filtros["fecha_desde"])
        if filtros.get("fecha_hasta"):
            condiciones.append(Pedido.Fecha <= filtros["fecha_hasta"])
        if filtros.get("sector_id"):
            condiciones.append(Pedido.sector_id == filtros["sector_id"])
        if filtros.get("estado"):
            condiciones.append(Pedido.estado == filtros["estado"])

        # Filtros sobre las solicitudes: el pedido entra si tiene al menos una que los cumple.
        condiciones_solicitud = _meal_request_conditions(filtros)
        if condiciones_solicitud:
            condiciones.append(
                select(SolicitudComida.solicitud_id)
                .join(Menu, Menu.menu_id == SolicitudComida.menu_id)
                .join(TipoMenu, TipoMenu.tipo_menu_id == SolicitudComida.tipoMenu_id)
                .where(SolicitudComida.pedido_id == Pedido.pedido_id, *condiciones_solicitud)
                .exists()
            )

        total = db.session.scalar(select(func.count()).select_from(Pedido).where(*condiciones)) or 0

        pedidos = db.session.scalars(
            select(Pedido)
            .options(joinedload(Pedido.sector))
            .where(*condiciones)
            .order_by(Pedido.Fecha.desc(), Pedido.pedido_id.desc())
            .offset((page - 1) * per_page)
            .limit(per_page)
        ).all()

        totales = AuthorizationService.calculate_totals([p.pedido_id for p in pedidos], filtros)

        return {
            "items": [
                {
                    "pedido_id": pedido.pedido_id,
                    "fecha": pedido.Fecha.isoformat(),
                    "estado": pedido.estado.value,
                    "sector": {"id": pedido.sector.sector_id, "nombre": pedido.sector.nombre},
                    "ultima_modificacion": _iso(pedido.ultimaModificacion),
                    "totales": totales[pedido.pedido_id],
                }
                for pedido in pedidos
            ],
            "page": page,
            "per_page": per_page,
            "total": total,
            "total_pages": (total + per_page - 1) // per_page,
        }

    @staticmethod
    def get_request_detail(request_id: int) -> dict:
        """Devuelve el detalle de un pedido para la pantalla de autorización.

        Incluye la revisión (quién y cuándo), el motivo de rechazo, las acciones que permite
        la pantalla (evaluate_editability), los totales y cada solicitud indicando si fue entregada.
        """
        pedido = db.session.scalars(
            select(Pedido)
            .options(
                joinedload(Pedido.sector),
                joinedload(Pedido.autorizacion).joinedload(Autorizacion.usuario),
                selectinload(Pedido.solicitudes).options(
                    joinedload(SolicitudComida.persona),
                    joinedload(SolicitudComida.menu),
                    joinedload(SolicitudComida.tipoMenu),
                ),
            )
            .where(Pedido.pedido_id == request_id)
        ).first()
        if pedido is None:
            raise NotFoundError("El pedido no existe.")

        entregadas = AuthorizationService._delivered_meal_request_ids(request_id)
        autorizacion = pedido.autorizacion

        solicitudes = sorted(
            pedido.solicitudes,
            key=lambda s: (s.persona.nombreCompleto.casefold(), ORDEN_COMIDAS[s.menu.tipoComida]),
        )

        return {
            "pedido_id": pedido.pedido_id,
            "fecha": pedido.Fecha.isoformat(),
            "estado": pedido.estado.value,
            "sector": {"id": pedido.sector.sector_id, "nombre": pedido.sector.nombre},
            "ultima_modificacion": _iso(pedido.ultimaModificacion),
            "revision": (
                {"usuario": autorizacion.usuario.nombreCompleto, "fechahora": _iso(autorizacion.fechahora)}
                if autorizacion else None
            ),
            "motivo_rechazo": pedido.motivo_rechazo,
            "permisos_ui": AuthorizationService.evaluate_editability(pedido, hay_entregas=bool(entregadas)),
            "totales": AuthorizationService.calculate_totals([request_id])[request_id],
            "solicitudes": [
                {
                    "solicitud_id": s.solicitud_id,
                    "persona": {"dni": s.persona.dni, "nombre_completo": s.persona.nombreCompleto},
                    "tipo_comida": s.menu.tipoComida.value,
                    "tipo_menu": s.tipoMenu.tipo.value,
                    "condicion": s.condicion.value if s.condicion else None,
                    "estado": s.estado.value,
                    "autorizada": s.estado in ESTADOS_AUTORIZADOS,
                    "entregada": s.solicitud_id in entregadas,
                }
                for s in solicitudes
            ],
        }

    @staticmethod
    def _delivered_meal_request_ids(pedido_id: int) -> set[int]:
        """Ids de las solicitudes del pedido que tienen una Entrega o están en estado ENTREGADA (una consulta)."""
        con_entrega = (
            select(Entrega.solicitud_id)
            .join(SolicitudComida, SolicitudComida.solicitud_id == Entrega.solicitud_id)
            .where(SolicitudComida.pedido_id == pedido_id)
        )
        en_estado_entregada = select(SolicitudComida.solicitud_id).where(
            SolicitudComida.pedido_id == pedido_id,
            SolicitudComida.estado == EstadoSolicitud.ENTREGADA,
        )
        return set(db.session.scalars(con_entrega.union(en_estado_entregada)))

    @staticmethod
    def _lock_request(pedido_id: int) -> Pedido:
        """Trae el pedido con SELECT ... FOR UPDATE, o lanza NotFoundError.

        Sin joinedload: PostgreSQL no permite FOR UPDATE sobre el lado nulo de un LEFT OUTER JOIN,
        y la autorización del pedido puede no existir.
        """
        pedido = db.session.scalars(
            select(Pedido).where(Pedido.pedido_id == pedido_id).with_for_update()
        ).first()
        if pedido is None:
            raise NotFoundError("El pedido no existe.")
        return pedido

    @staticmethod
    def _lock_meal_requests(pedido_id: int) -> list[SolicitudComida]:
        """Trae las solicitudes del pedido con SELECT ... FOR UPDATE.

        Va antes de calcular las entregadas: una entrega en curso termina primero y se ve,
        y una que llega después espera a que termine esta operación.
        """
        return list(db.session.scalars(
            select(SolicitudComida).where(SolicitudComida.pedido_id == pedido_id).with_for_update()
        ).all())

    @staticmethod
    def _check_version(pedido: Pedido, enviada: datetime):
        """Lanza ConflictError si el pedido cambió desde que el cliente lo leyó.

        Compara datetime con zona horaria: el mismo instante en otra zona es la misma versión.
        """
        if enviada != pedido.ultimaModificacion:
            raise ConflictError(
                "El pedido fue modificado mientras lo revisabas. Recargalo y volvé a intentar.",
                detalle={"motivo": "version_desactualizada",
                         "ultima_modificacion_actual": _iso(pedido.ultimaModificacion)},
            )

    @staticmethod
    def _editability_conflict(motivo_bloqueo: str) -> ConflictError:
        """Arma el ConflictError que corresponde al motivo por el que no se puede operar."""
        return ConflictError(MENSAJES_BLOQUEO[motivo_bloqueo], detalle={"motivo": motivo_bloqueo})

    @staticmethod
    def _record_history(solicitud: SolicitudComida, estado_anterior: EstadoSolicitud,
                             estado_nuevo: EstadoSolicitud, operacion: str, usuario_id: int, momento: datetime):
        """Agrega a la sesión el cambio de estado de una solicitud, sin hacer commit."""
        db.session.add(HistorialAutorizacion(
            solicitud_id=solicitud.solicitud_id,
            pedido_id=solicitud.pedido_id,
            usuario_id=usuario_id,
            operacion=operacion,
            estado_anterior=estado_anterior,
            estado_nuevo=estado_nuevo,
            fechahora=momento,
        ))

    @staticmethod
    def _save_authorization(pedido: Pedido, usuario_id: int, resultado: bool, momento: datetime) -> Autorizacion:
        """Actualiza la Autorizacion del pedido o la crea si no tiene (hay una sola por pedido)."""
        autorizacion = pedido.autorizacion
        if autorizacion is None:
            autorizacion = Autorizacion(pedido=pedido, usuario_id=usuario_id, resultado=resultado, fechahora=momento)
            db.session.add(autorizacion)
        else:
            autorizacion.usuario_id = usuario_id
            autorizacion.resultado = resultado
            autorizacion.fechahora = momento
        return autorizacion

    @staticmethod
    def _validate_decision_content(decisiones: dict[int, bool], solicitudes: list[SolicitudComida]):
        """Exige que las decisiones sean exactamente las de las solicitudes del pedido."""
        ids_pedido = {solicitud.solicitud_id for solicitud in solicitudes}
        ajenas = sorted(set(decisiones) - ids_pedido)
        if ajenas:
            raise ValidationError("Los datos de la autorización son inválidos.",
                                  campos={"decisiones": "Hay solicitudes que no pertenecen al pedido."},
                                  detalle={"ajenas": ajenas})
        faltantes = sorted(ids_pedido - set(decisiones))
        if faltantes:
            raise ValidationError("Los datos de la autorización son inválidos.",
                                  campos={"decisiones": "Falta la decisión de algunas solicitudes del pedido."},
                                  detalle={"faltantes": faltantes})

    @staticmethod
    def authorize_request(request_id: int, user_id: int, payload) -> dict:
        """Autoriza o corrige las solicitudes de un pedido y devuelve el detalle actualizado.

        Orden: formato (400), existencia (404), editabilidad (409), versión (409) y contenido (400).
        El contenido va después de la versión: si el Jefe de Servicio modificó el pedido, las
        solicitudes cambian de id y lo correcto es avisar que hay que recargar.
        Si no queda ninguna solicitud autorizada, el pedido se rechaza de forma definitiva.
        """
        datos, errores = validar_decisiones(payload)
        if errores:
            raise ValidationError("Los datos de la autorización son inválidos.", campos=errores)
        decisiones = datos["decisiones"]

        try:
            pedido = AuthorizationService._lock_request(request_id)
            solicitudes = AuthorizationService._lock_meal_requests(request_id)

            entregadas = AuthorizationService._delivered_meal_request_ids(request_id)
            editabilidad = AuthorizationService.evaluate_editability(pedido, hay_entregas=bool(entregadas))
            if not editabilidad["puede_autorizar"]:
                raise AuthorizationService._editability_conflict(editabilidad["motivo_bloqueo"])

            AuthorizationService._check_version(pedido, datos["ultima_modificacion"])
            AuthorizationService._validate_decision_content(decisiones, solicitudes)

            estado_previo = pedido.estado
            nuevos_estados = {
                s.solicitud_id: EstadoSolicitud.AUTORIZADA if decisiones[s.solicitud_id] else EstadoSolicitud.RECHAZADA
                for s in solicitudes
            }
            cambiadas = [s for s in solicitudes if s.estado != nuevos_estados[s.solicitud_id]]

            # Reenviar lo mismo no escribe nada, así no se genera una versión nueva.
            if estado_previo == EstadoPedido.AUTORIZADO and not cambiadas:
                db.session.rollback()
                return AuthorizationService.get_request_detail(request_id)

            hay_autorizadas = any(decisiones.values())
            if not hay_autorizadas:
                operacion = OPERACION_RECHAZO
            elif estado_previo == EstadoPedido.CONFIRMADO:
                operacion = OPERACION_AUTORIZACION
            else:
                operacion = OPERACION_CORRECCION

            momento = now_local()
            autorizacion = AuthorizationService._save_authorization(pedido, user_id, hay_autorizadas, momento)

            for solicitud in cambiadas:
                estado_nuevo = nuevos_estados[solicitud.solicitud_id]
                AuthorizationService._record_history(
                    solicitud, solicitud.estado, estado_nuevo, operacion, user_id, momento
                )
                solicitud.estado = estado_nuevo
                solicitud.autorizacion = autorizacion if estado_nuevo == EstadoSolicitud.AUTORIZADA else None

            if hay_autorizadas:
                pedido.estado = EstadoPedido.AUTORIZADO
            else:
                pedido.estado = EstadoPedido.RECHAZADO
                pedido.motivo_rechazo = datos["motivo"]
                pedido.rechazado_por_id = user_id
            pedido.ultimaModificacion = momento

            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

        logger.info("Pedido %s %s por usuario %s: %s solicitudes cambiadas",
                    request_id, operacion, user_id, len(cambiadas))
        return AuthorizationService.get_request_detail(request_id)

    @staticmethod
    def reject_request(request_id: int, user_id: int, payload) -> dict:
        """Rechaza un pedido confirmado con motivo obligatorio y devuelve el detalle actualizado."""
        datos, errores = validar_rechazo(payload)
        if errores:
            raise ValidationError("Los datos del rechazo son inválidos.", campos=errores)

        try:
            pedido = AuthorizationService._lock_request(request_id)
            solicitudes = AuthorizationService._lock_meal_requests(request_id)

            entregadas = AuthorizationService._delivered_meal_request_ids(request_id)
            editabilidad = AuthorizationService.evaluate_editability(pedido, hay_entregas=bool(entregadas))
            if not editabilidad["puede_rechazar"]:
                raise AuthorizationService._editability_conflict(
                    editabilidad["motivo_bloqueo"] or MOTIVO_AUTORIZADO
                )

            AuthorizationService._check_version(pedido, datos["ultima_modificacion"])

            momento = now_local()
            cambiadas = [s for s in solicitudes if s.estado != EstadoSolicitud.RECHAZADA]
            for solicitud in cambiadas:
                AuthorizationService._record_history(
                    solicitud, solicitud.estado, EstadoSolicitud.RECHAZADA, OPERACION_RECHAZO, user_id, momento
                )
                solicitud.estado = EstadoSolicitud.RECHAZADA
                solicitud.autorizacion = None

            AuthorizationService._save_authorization(pedido, user_id, False, momento)
            pedido.estado = EstadoPedido.RECHAZADO
            pedido.motivo_rechazo = datos["motivo"]
            pedido.rechazado_por_id = user_id
            pedido.ultimaModificacion = momento

            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

        logger.info("Pedido %s %s por usuario %s: %s solicitudes cambiadas",
                    request_id, OPERACION_RECHAZO, user_id, len(cambiadas))
        return AuthorizationService.get_request_detail(request_id)

    ############################## Calendario y almuerzos de residentes ##############################

    @staticmethod
    def get_request_dates(filtros: dict) -> dict:
        """Cantidad de pedidos por estado en cada fecha del rango, y las fechas con datos más cercanas.

        Recibe los datos ya validados por validar_filtros_fechas. Tres consultas en total: las
        cantidades agrupadas por fecha, la fecha anterior y la fecha siguiente con pedidos.
        """
        desde, hasta = filtros["fecha_desde"], filtros["fecha_hasta"]
        condiciones = []
        if filtros.get("sector_id"):
            condiciones.append(Pedido.sector_id == filtros["sector_id"])
        if filtros.get("estado"):
            condiciones.append(Pedido.estado == filtros["estado"])

        filas = db.session.execute(
            select(
                Pedido.Fecha,
                func.count().filter(Pedido.estado == EstadoPedido.CONFIRMADO).label("pendientes"),
                func.count().filter(Pedido.estado == EstadoPedido.AUTORIZADO).label("autorizados"),
                func.count().filter(Pedido.estado == EstadoPedido.RECHAZADO).label("rechazados"),
                func.count().label("total"),
            )
            .where(Pedido.Fecha >= desde, Pedido.Fecha <= hasta, *condiciones)
            .group_by(Pedido.Fecha)
            .order_by(Pedido.Fecha)
        ).all()
        anterior = db.session.scalar(select(func.max(Pedido.Fecha)).where(Pedido.Fecha < desde, *condiciones))
        siguiente = db.session.scalar(select(func.min(Pedido.Fecha)).where(Pedido.Fecha > hasta, *condiciones))

        return {
            "fechas": [
                {"fecha": fila.Fecha.isoformat(), "pendientes": fila.pendientes, "autorizados": fila.autorizados,
                 "rechazados": fila.rechazados, "total": fila.total}
                for fila in filas
            ],
            "fecha_anterior_con_datos": anterior.isoformat() if anterior else None,
            "fecha_siguiente_con_datos": siguiente.isoformat() if siguiente else None,
        }

    @staticmethod
    def generate_resident_lunches(usuario_id: int, payload) -> dict:
        """Genera un almuerzo autorizado por residente activo y fecha en el pedido del sector Residentes.

        Los almuerzos no tienen condición ni consumen cupo. Se omite al residente excluido, al que
        ya tiene el almuerzo en ese pedido, al que lo tiene vigente en otro sector y a todos si el
        pedido de esa fecha está rechazado. Las lecturas son un número fijo de consultas, sin
        importar cuántos residentes o fechas haya. Todo se guarda en una sola transacción.
        """
        momento = now_local()
        datos, errores = validar_generacion_residentes(payload)
        if errores:
            raise ValidationError("Los datos de la generación son inválidos.", campos=errores)
        desde, hasta, excluir = datos["desde"], datos["hasta"], datos["excluir"]
        fechas = [desde + timedelta(days=dias) for dias in range((hasta - desde).days + 1)]

        try:
            sector = db.session.scalar(select(Sector).where(Sector.es_residentes.is_(True)))
            if sector is None or not sector.activo:
                raise ValidationError("No existe el sector Residentes. Debe crearlo el Administrador.")

            residentes = db.session.scalars(
                select(Persona)
                .join(TipoPersona, TipoPersona.tipo_persona_id == Persona.tipo_id)
                .where(TipoPersona.TipoPersona == TIPO_RESIDENTE, Persona.activo.is_(True))
                .order_by(Persona.nombreCompleto, Persona.dni)
            ).all()

            asignadas = MealAssignmentService.find_assigned_meals(
                [r.dni for r in residentes if r.dni not in excluir], fechas, TipoComida.ALMUERZO,
                excluir_sector_id=sector.sector_id,
            )

            # Bloqueo sin joinedload (ver _lock_request). selectinload es una consulta aparte y no lo afecta.
            pedidos = {pedido.Fecha: pedido for pedido in db.session.scalars(
                select(Pedido)
                .options(selectinload(Pedido.autorizacion))
                .where(Pedido.sector_id == sector.sector_id, Pedido.Fecha.in_(fechas))
                .with_for_update()
            ).all()}

            # Cualquier almuerzo ya cargado en el pedido de Residentes cuenta, aunque esté no autorizado:
            # esa decisión es del Servicio de Alimentación y no se pisa.
            ya_generados = set()
            if pedidos:
                ya_generados = {(fila.pedido_id, fila.persona_dni) for fila in db.session.execute(
                    select(SolicitudComida.pedido_id, SolicitudComida.persona_dni)
                    .join(Menu, Menu.menu_id == SolicitudComida.menu_id)
                    .where(SolicitudComida.pedido_id.in_([p.pedido_id for p in pedidos.values()]),
                           Menu.tipoComida == TipoComida.ALMUERZO)
                )}

            omitidos = []
            a_crear = {}  # fecha -> residentes a los que se les genera el almuerzo
            for fecha in fechas:
                pedido = pedidos.get(fecha)
                for residente in residentes:
                    if residente.dni in excluir:
                        motivo = OMISION_EXCLUIDO
                    elif pedido is not None and pedido.estado == EstadoPedido.RECHAZADO:
                        motivo = OMISION_PEDIDO_RECHAZADO
                    elif pedido is not None and (pedido.pedido_id, residente.dni) in ya_generados:
                        motivo = OMISION_YA_GENERADO
                    elif (residente.dni, fecha) in asignadas:
                        motivo = OMISION_YA_ASIGNADO
                    else:
                        a_crear.setdefault(fecha, []).append(residente)
                        continue
                    omision = {"dni": residente.dni, "nombre_completo": residente.nombreCompleto,
                               "fecha": fecha.isoformat(), "motivo": motivo}
                    if motivo == OMISION_YA_ASIGNADO:
                        omision["sector"] = asignadas[(residente.dni, fecha)]["sector"]
                    omitidos.append(omision)

            resumen_pedidos = []
            nuevas = []
            if a_crear:
                personas = {r.dni: r for lista in a_crear.values() for r in lista}
                # Depende de RequestService._buscar_menus (Pedidos): el Menu sale del tipo de menú
                # de la ficha de la persona, y si no existe lo crea. Una consulta por tipo de menú.
                menus = RequestService._buscar_menus(
                    [{"tipoComida": TipoComida.ALMUERZO, "personas": list(personas)}], personas, usuario_id
                )

                for fecha, residentes_fecha in a_crear.items():
                    pedido = pedidos.get(fecha)
                    creado = pedido is None
                    if creado:
                        pedido = Pedido(Fecha=fecha, usuario_id=usuario_id, sector_id=sector.sector_id,
                                        estado=EstadoPedido.AUTORIZADO, fechaCreacion=momento)
                        db.session.add(pedido)
                    # Un pedido confirmado no puede quedar con solicitudes autorizadas adentro.
                    pedido.estado = EstadoPedido.AUTORIZADO
                    pedido.ultimaModificacion = momento
                    autorizacion = pedido.autorizacion or AuthorizationService._save_authorization(
                        pedido, usuario_id, True, momento
                    )

                    for residente in residentes_fecha:
                        solicitud = SolicitudComida(
                            pedido=pedido,
                            persona_dni=residente.dni,
                            menu=menus[(residente.tipoMenu_id, TipoComida.ALMUERZO)],
                            tipoMenu_id=residente.tipoMenu_id,
                            condicion=None,
                            estado=EstadoSolicitud.AUTORIZADA,
                            autorizacion=autorizacion,
                        )
                        db.session.add(solicitud)
                        nuevas.append(solicitud)
                    resumen_pedidos.append((fecha, pedido, creado, len(residentes_fecha)))

                db.session.flush()  # para tener los ids de las solicitudes en el historial
                for solicitud in nuevas:
                    AuthorizationService._record_history(
                        solicitud, EstadoSolicitud.PENDIENTE, EstadoSolicitud.AUTORIZADA,
                        OPERACION_RESIDENTES, usuario_id, momento,
                    )

            # Se arma antes del commit: después, leer pedido_id volvería a consultar cada pedido.
            resultado = {
                "generados": len(nuevas),
                "pedidos": [
                    {"fecha": fecha.isoformat(), "pedido_id": pedido.pedido_id, "creado": creado, "agregados": agregados}
                    for fecha, pedido, creado, agregados in resumen_pedidos
                ],
                "omitidos": omitidos,
            }
            db.session.commit()
        except IntegrityError:
            # Dos generaciones a la vez crearon el mismo pedido (sector, fecha): la segunda no se guarda.
            db.session.rollback()
            raise ConflictError("Otra generación de almuerzos de residentes se guardó al mismo tiempo. "
                                "Volvé a intentar.")
        except Exception:
            db.session.rollback()
            raise

        logger.info("Almuerzos de residentes generados por usuario %s: %s generados, %s omitidos, rango %s a %s",
                    usuario_id, resultado["generados"], len(omitidos), desde, hasta)
        return resultado


############################## Auxiliares del módulo ##############################

def _iso(valor: datetime | None) -> str | None:
    """Serializa fecha y hora siempre con microsegundos, aunque valgan 0.

    La versión del pedido (ultima_modificacion) viaja como este texto y el servidor la compara como datetime:
    con microsegundos siempre, el cliente devuelve exactamente el mismo instante que recibió.
    """
    return valor.isoformat(timespec="microseconds") if valor else None


def _empty_totals() -> dict:
    """Estructura de totales en cero para un bloque (pedidas o autorizadas)."""
    return {"total": 0, "regulares": 0, "excepciones": 0, "sin_condicion": 0, "por_comida": {}}


def _condition_key(condicion: CondicionSolicitud | None) -> str:
    """Clave del total según la condición; None son los almuerzos de residentes."""
    if condicion == CondicionSolicitud.REGULAR:
        return "regulares"
    if condicion == CondicionSolicitud.EXCEPCION:
        return "excepciones"
    return "sin_condicion"


def _meal_request_conditions(filtros: dict) -> list:
    """Condiciones SQL sobre las solicitudes según tipo_comida, tipo_menu y condicion.

    Suponen que la consulta ya hace join con Menu y con TipoMenu (por SolicitudComida.tipoMenu_id).
    Se usan igual en el EXISTS del listado y en calculate_totals, para que filtren lo mismo.
    """
    condiciones = []
    if filtros.get("tipo_comida"):
        condiciones.append(Menu.tipoComida == filtros["tipo_comida"])
    if filtros.get("tipo_menu"):
        condiciones.append(TipoMenu.tipo == filtros["tipo_menu"])
    if filtros.get("condicion"):
        condiciones.append(SolicitudComida.condicion == filtros["condicion"])
    return condiciones
    

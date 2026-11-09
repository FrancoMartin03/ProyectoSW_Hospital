import logging
from datetime import date, datetime

from sqlalchemy import func, select
from sqlalchemy.orm import joinedload, selectinload

from src.core.database import db
from src.core.enums.pedido_enum import EstadoPedido
from src.core.enums.tipoComida_enum import TipoComida
from src.core.excepciones.excepciones import ConflictError, NotFoundError, ValidationError
from src.core.modelos.autorizaciones.autorizacion import Autorizacion
from src.core.modelos.autorizaciones.historialAutorizacion import HistorialAutorizacion
from src.core.modelos.entregas.entrega import Entrega
from src.core.modelos.pedidos.pedido import Pedido
from src.core.modelos.sectores.sector import Sector
from src.core.modelos.solicitudes.menu import Menu
from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
from src.core.modelos.solicitudes.tipoMenu import TipoMenu
from src.core.enums.solicitud_enum import CondicionSolicitud, EstadoSolicitud
from src.core.utils.time import now_local, today_local
from src.core.validators.authorization_validator import MAX_POR_PAGINA, validar_decisiones, validar_rechazo

logger = logging.getLogger(__name__)

# Motivos por los que un pedido queda en solo lectura (ver evaluar_editabilidad).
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

    @staticmethod
    def get_paginated_requests(page=1, per_page=25, filters=None):
           """Devuelve pedidos paginados y aplica los filtros recibidos."""
           page = max(page or 1, 1)
           per_page = min(max(per_page or 25, 1), 100)
           filters = filters or {}
           conditions = []
   
           # Aplicamos los filtros a la consulta, los parametros van por referencia, por eso no hace falta asignar el resultado a una variable
           AuthorizationService.get_filters_conditions(conditions, filters)
   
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
                   solicitud.estado == EstadoSolicitud.AUTORIZADA
                     for solicitud in pedido.solicitudes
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
    def get_request_detail(request_id: int, filters=None):

        filters = filters or {}

        pedido = AuthorizationService._get_request_model(request_id)
        AuthorizationService.validate_request_exists(pedido)

        solicitudes = list(pedido.solicitudes)

        if filters.get("tipo_comida"):
            tipo_comida = filters["tipo_comida"].strip().casefold()
            solicitudes = [
                solicitud
                for solicitud in solicitudes
                if solicitud.menu.tipoComida.value.casefold() == tipo_comida
                or solicitud.menu.tipoComida.name.casefold() == tipo_comida
            ]
        if filters.get("tipo_menu"):
            tipo_menu = filters["tipo_menu"].strip().casefold()
            solicitudes = [
                solicitud
                for solicitud in solicitudes
                if solicitud.tipoMenu.tipo.value.casefold() == tipo_menu
                or solicitud.tipoMenu.tipo.name.casefold() == tipo_menu
            ]

        return AuthorizationService.build_request_detail_dto(pedido, solicitudes)

    @staticmethod
    def authorize_request(request_id: int, user_id: int, decisions: list[dict]):
        # Para autorizar necesitamos el modelo Pedido
        pedido = AuthorizationService._get_request_model(request_id)

        # Validamos que el pedido exista y esté en estado CONFIRMADO,
        # y que las decisiones sean válidas para las solicitudes del pedido.
        AuthorizationService.validate_request_status(pedido)
        
        #si no hay solicitudes en el pedido, no tiene sentido autorizarlo, así que lanzamos un ValueError
        solicitudes = list(pedido.solicitudes)
        if not solicitudes:
            raise ValueError("El pedido no tiene solicitudes para autorizar.")
        
        #Si hay solicitudes, validamos que las decisiones sean válidas para esas solicitudes: que haya una decisión para cada solicitud y que las decisiones sean booleanas.
        AuthorizationService.validate_decisions(solicitudes, decisions)

        
        autorizacion = Autorizacion(
            resultado=any(decision["autorizada"] for decision in decisions),
            fechahora=now_local(),
            usuario_id=user_id,
            pedido_id=request_id,
        )
        # Aplicamos las decisiones a las solicitudes, asociando las autorizadas a la autorización y dejando las rechazadas sin autorización.
        autorizadas = AuthorizationService.apply_decisions(solicitudes, decisions, autorizacion)
        # Actualizamos el estado del pedido según si hay solicitudes autorizadas o no, y guardamos la autorización en la base de datos.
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
        # Se obtiene el pedido.
        pedido = AuthorizationService._get_request_model(request_id)
        # Se verifica que esté CONFIRMADO.
        AuthorizationService.validate_request_status(pedido)
        
        # Se obtienen todas sus solicitudes.
        solicitudes = list(pedido.solicitudes)
        #si no hay solicitudes en el pedido, error
        if not solicitudes:
            raise ValueError("El pedido no tiene solicitudes para rechazar.")

        #Creamos una autorización con resultado rechazado para asignar al pedido con una Autorizacion
        autorizacion = Autorizacion(
            resultado=False,
            fechahora=now_local(),
            usuario_id=user_id,
            pedido_id=request_id,
        )

        # Se generan decisiones negativas para todas.
        rechazadas = AuthorizationService.reject_all_solicitations(solicitudes)
        #modificamos el estado del pedido a RECHAZADO y guardamos la autorización en la base de datos.
        pedido.estado = EstadoPedido.RECHAZADO
        autorizacion.resultado = False 

        
        try:
            db.session.add(autorizacion)
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise
        return AuthorizationService.build_authorization_dto(autorizacion, pedido, rechazadas, solicitudes)

    ############################## API del Servicio de Alimentación ##############################
    # Funciones para el portal: listado, detalle, totales y reglas de editabilidad.
    # Lanzan excepciones de src.core.excepciones (nunca ValueError).

    @staticmethod
    def evaluar_editabilidad(pedido: Pedido, hay_entregas: bool, hoy: date | None = None) -> dict:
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
    def calcular_totales(pedido_ids: list[int], filtros: dict | None = None) -> dict[int, dict]:
        """Devuelve, por pedido, los totales pedidos y autorizados por comida y tipo de menú.

        Una sola consulta con GROUP BY para todos los pedidos. Si filtros trae tipo_comida,
        tipo_menu o condicion, solo se cuentan las solicitudes que los cumplen.
        El tipo de menú es el de la solicitud (el que quedó guardado al pedir), no el del menú.
        """
        resultado = {
            pedido_id: {"pedidas": _totales_vacios(), "autorizadas": _totales_vacios()}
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
                   *_condiciones_solicitud(filtros or {}))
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
                totales[_clave_condicion(fila.condicion)] += cantidad
                por_menu = totales["por_comida"].setdefault(fila.tipoComida.value, {})
                por_menu[fila.tipo.value] = por_menu.get(fila.tipo.value, 0) + cantidad

        return resultado

    @staticmethod
    def listar_pedidos(filtros: dict) -> dict:
        """Lista pedidos para el Servicio de Alimentación con filtros, paginación y totales.

        Recibe los datos ya validados por validar_filtros_listado. Hace tres consultas en total,
        sin importar cuántos pedidos haya en la página: contar, traer la página y los totales.
        """
        page = filtros.get("page") or 1
        per_page = filtros.get("per_page") or MAX_POR_PAGINA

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
        condiciones_solicitud = _condiciones_solicitud(filtros)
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

        totales = AuthorizationService.calcular_totales([p.pedido_id for p in pedidos], filtros)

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
    def obtener_detalle(pedido_id: int) -> dict:
        """Devuelve el detalle de un pedido para la pantalla de autorización.

        Incluye la revisión (quién y cuándo), el motivo de rechazo, las acciones que permite
        la pantalla (evaluar_editabilidad), los totales y cada solicitud indicando si fue entregada.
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
            .where(Pedido.pedido_id == pedido_id)
        ).first()
        if pedido is None:
            raise NotFoundError("El pedido no existe.")

        entregadas = AuthorizationService._solicitudes_entregadas(pedido_id)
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
            "permisos_ui": AuthorizationService.evaluar_editabilidad(pedido, hay_entregas=bool(entregadas)),
            "totales": AuthorizationService.calcular_totales([pedido_id])[pedido_id],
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
    def _solicitudes_entregadas(pedido_id: int) -> set[int]:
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
    def _bloquear_pedido(pedido_id: int) -> Pedido:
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
    def _bloquear_solicitudes(pedido_id: int) -> list[SolicitudComida]:
        """Trae las solicitudes del pedido con SELECT ... FOR UPDATE.

        Va antes de calcular las entregadas: una entrega en curso termina primero y se ve,
        y una que llega después espera a que termine esta operación.
        """
        return list(db.session.scalars(
            select(SolicitudComida).where(SolicitudComida.pedido_id == pedido_id).with_for_update()
        ).all())

    @staticmethod
    def _verificar_version(pedido: Pedido, enviada: datetime):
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
    def _conflicto_por_editabilidad(motivo_bloqueo: str) -> ConflictError:
        """Arma el ConflictError que corresponde al motivo por el que no se puede operar."""
        return ConflictError(MENSAJES_BLOQUEO[motivo_bloqueo], detalle={"motivo": motivo_bloqueo})

    @staticmethod
    def _registrar_historial(solicitud: SolicitudComida, estado_anterior: EstadoSolicitud,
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
    def _guardar_autorizacion(pedido: Pedido, usuario_id: int, resultado: bool, momento: datetime) -> Autorizacion:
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
    def _validar_contenido_decisiones(decisiones: dict[int, bool], solicitudes: list[SolicitudComida]):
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
    def autorizar_pedido(pedido_id: int, usuario_id: int, payload) -> dict:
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
            pedido = AuthorizationService._bloquear_pedido(pedido_id)
            solicitudes = AuthorizationService._bloquear_solicitudes(pedido_id)

            entregadas = AuthorizationService._solicitudes_entregadas(pedido_id)
            editabilidad = AuthorizationService.evaluar_editabilidad(pedido, hay_entregas=bool(entregadas))
            if not editabilidad["puede_autorizar"]:
                raise AuthorizationService._conflicto_por_editabilidad(editabilidad["motivo_bloqueo"])

            AuthorizationService._verificar_version(pedido, datos["ultima_modificacion"])
            AuthorizationService._validar_contenido_decisiones(decisiones, solicitudes)

            estado_previo = pedido.estado
            nuevos_estados = {
                s.solicitud_id: EstadoSolicitud.AUTORIZADA if decisiones[s.solicitud_id] else EstadoSolicitud.RECHAZADA
                for s in solicitudes
            }
            cambiadas = [s for s in solicitudes if s.estado != nuevos_estados[s.solicitud_id]]

            # Reenviar lo mismo no escribe nada, así no se genera una versión nueva.
            if estado_previo == EstadoPedido.AUTORIZADO and not cambiadas:
                db.session.rollback()
                return AuthorizationService.obtener_detalle(pedido_id)

            hay_autorizadas = any(decisiones.values())
            if not hay_autorizadas:
                operacion = OPERACION_RECHAZO
            elif estado_previo == EstadoPedido.CONFIRMADO:
                operacion = OPERACION_AUTORIZACION
            else:
                operacion = OPERACION_CORRECCION

            momento = now_local()
            autorizacion = AuthorizationService._guardar_autorizacion(pedido, usuario_id, hay_autorizadas, momento)

            for solicitud in cambiadas:
                estado_nuevo = nuevos_estados[solicitud.solicitud_id]
                AuthorizationService._registrar_historial(
                    solicitud, solicitud.estado, estado_nuevo, operacion, usuario_id, momento
                )
                solicitud.estado = estado_nuevo
                solicitud.autorizacion = autorizacion if estado_nuevo == EstadoSolicitud.AUTORIZADA else None

            if hay_autorizadas:
                pedido.estado = EstadoPedido.AUTORIZADO
            else:
                pedido.estado = EstadoPedido.RECHAZADO
                pedido.motivo_rechazo = datos["motivo"]
                pedido.rechazado_por_id = usuario_id
            pedido.ultimaModificacion = momento

            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

        logger.info("Pedido %s %s por usuario %s: %s solicitudes cambiadas",
                    pedido_id, operacion, usuario_id, len(cambiadas))
        return AuthorizationService.obtener_detalle(pedido_id)

    @staticmethod
    def rechazar_pedido(pedido_id: int, usuario_id: int, payload) -> dict:
        """Rechaza un pedido confirmado con motivo obligatorio y devuelve el detalle actualizado."""
        datos, errores = validar_rechazo(payload)
        if errores:
            raise ValidationError("Los datos del rechazo son inválidos.", campos=errores)

        try:
            pedido = AuthorizationService._bloquear_pedido(pedido_id)
            solicitudes = AuthorizationService._bloquear_solicitudes(pedido_id)

            entregadas = AuthorizationService._solicitudes_entregadas(pedido_id)
            editabilidad = AuthorizationService.evaluar_editabilidad(pedido, hay_entregas=bool(entregadas))
            if not editabilidad["puede_rechazar"]:
                raise AuthorizationService._conflicto_por_editabilidad(
                    editabilidad["motivo_bloqueo"] or MOTIVO_AUTORIZADO
                )

            AuthorizationService._verificar_version(pedido, datos["ultima_modificacion"])

            momento = now_local()
            cambiadas = [s for s in solicitudes if s.estado != EstadoSolicitud.RECHAZADA]
            for solicitud in cambiadas:
                AuthorizationService._registrar_historial(
                    solicitud, solicitud.estado, EstadoSolicitud.RECHAZADA, OPERACION_RECHAZO, usuario_id, momento
                )
                solicitud.estado = EstadoSolicitud.RECHAZADA
                solicitud.autorizacion = None

            AuthorizationService._guardar_autorizacion(pedido, usuario_id, False, momento)
            pedido.estado = EstadoPedido.RECHAZADO
            pedido.motivo_rechazo = datos["motivo"]
            pedido.rechazado_por_id = usuario_id
            pedido.ultimaModificacion = momento

            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

        logger.info("Pedido %s %s por usuario %s: %s solicitudes cambiadas",
                    pedido_id, OPERACION_RECHAZO, usuario_id, len(cambiadas))
        return AuthorizationService.obtener_detalle(pedido_id)







    ############################## Métodos auxiliares privados ##############################
    #########################################################################################

    @staticmethod
    def get_filters_conditions(conditions=[], filters=None):
           if filters.get("fecha_desde"):
               # append lo usamos para no tener que hacer un if else gigante, si no hay fecha_desde no hace nada
               conditions.append(Pedido.Fecha >= date.fromisoformat(filters["fecha_desde"]))
           if filters.get("fecha_hasta"):
               conditions.append(Pedido.Fecha <= date.fromisoformat(filters["fecha_hasta"]))
   
           # Filtrado por sector y estado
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
   
    # Si el pedido no existe o no está CONFIRMADO, lanzamos excepción para que el controlador devuelva un error 404 o 400 según corresponda
    @staticmethod
    def validate_request_status(pedido: Pedido | None):
        AuthorizationService.validate_request_exists(pedido)
        if pedido.estado != EstadoPedido.CONFIRMADO:
            raise ValueError("El pedido no está en estado CONFIRMADO.")

    @staticmethod
    def validate_request_exists(pedido: Pedido | None):
        if pedido is None:
            raise ValueError("Pedido no encontrado.")


    #validar las decisiones recibidas para autorizar o rechazar un pedido, 
    # asegurando que haya una decisión para cada solicitud del pedido y que las decisiones sean válidas
    @staticmethod
    def validate_decisions(solicitudes: list[SolicitudComida], decisions: list[dict]):
        # si no es una lista, lanzamos un ValueError
        if not isinstance(decisions, list):
            raise ValueError("Se requiere una decisión para cada solicitud del pedido.")
        
        # obtenemos los ids de las solicitudes del pedido 
        # y los comparamos con los ids de las decisiones recibidas
        ids_solicitudes = {solicitud.solicitud_id for solicitud in solicitudes}
        # si no hay solicitudes ni decisiones, no hacemos nada, porque no hay nada que validar
        if not ids_solicitudes and not decisions:
            return
        if not decisions:
            raise ValueError("Se requiere una decisión para cada solicitud del pedido.")

        # validamos que cada decisión tenga un solicitud_id y un valor booleano para autorizada,
        # y que el solicitud_id pertenezca al pedido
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

        # validamos que haya una decisión para cada solicitud del pedido    
        if set(decisiones_por_id) != ids_solicitudes:
            raise ValueError("Se requiere una decisión para cada solicitud del pedido.")

    #rechazar todas las solicitudes
    @staticmethod
    def reject_all_solicitations(solicitudes: list[SolicitudComida]):
        for solicitud in solicitudes:
            solicitud.autorizacion = None
            solicitud.estado = EstadoSolicitud.RECHAZADA
        return solicitudes

    #aplicamos cada decision validada (que sean booleanas y pertenezcan al pedido) a cada solicitud del pedido.
    @staticmethod
    def apply_decisions(solicitudes, decisions, autorizacion):
        decisiones = {item["solicitud_id"]: item["autorizada"] for item in decisions}
        autorizadas = []

        #para cada solicitud del pedido, si la decisión es True, 
        # la asociamos a la autorización y la agregamos a la lista de autorizadas
        for solicitud in solicitudes:
            if decisiones[solicitud.solicitud_id]:
                solicitud.autorizacion = autorizacion
                solicitud.estado = EstadoSolicitud.AUTORIZADA
                autorizadas.append(solicitud)
            else:
                solicitud.autorizacion = None
                solicitud.estado = EstadoSolicitud.RECHAZADA

        return autorizadas

    @staticmethod
    def update_request(pedido, autorizacion, autorizadas):
        #autorizadas es la lista de solicitudes proveniente de apply_decisions, que contiene las solicitudes que fueron autorizadas y las que no tienen su campo en None.
        estaAprobado = bool(autorizadas) # bool(autorizadas) devuelve True si hay al menos una solicitud autorizada, False si no hay ninguna.
        pedido.estado = EstadoPedido.AUTORIZADO if estaAprobado else EstadoPedido.RECHAZADO
        autorizacion.resultado = estaAprobado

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
                tipo_menu_nombre=solicitud.tipoMenu.tipo.value,
                condicion=solicitud.condicion.value if solicitud.condicion else None,
                autorizada=True,
            )
            for solicitud in autorizadas
        ]
        return dto

    @staticmethod
    def build_request_detail_dto(pedido: Pedido, solicitudes = None):
        from src.core.DTOs.authorization_dto import PedidoDetalleDTO, SolicitudDetalladaDTO
        if solicitudes is None: # si no se pasan solicitudes, las obtenemos del pedido
            solicitudes = list(pedido.solicitudes)
        solicitudes = [
            SolicitudDetalladaDTO(
                solicitud_id=solicitud.solicitud_id,
                persona_dni=solicitud.persona.dni,
                persona_nombre=solicitud.persona.nombreCompleto,
                menu_nombre=solicitud.menu.tipoComida.value,
                tipo_menu_nombre=solicitud.tipoMenu.tipo.value,
                condicion=solicitud.condicion.value if solicitud.condicion else None,
                autorizada=solicitud.estado == EstadoSolicitud.AUTORIZADA
            )
            for solicitud in solicitudes
        ]
        return PedidoDetalleDTO(
            pedido_id=pedido.pedido_id,
            fecha=pedido.Fecha.isoformat(),
            estado=pedido.estado.value,
            sector=pedido.sector.nombre,
            solicitudes=solicitudes,
        )

    # obtiene un pedido con todas las relaciones necesarias para trabajar con él, incluyendo sector, solicitudes, persona, menú, tipo de menú y autorización
    @staticmethod
    def _get_request_model(request_id: int):
        """Obtiene el Pedido con las relaciones necesarias para trabajar con él."""
        return db.session.scalars(
            select(Pedido)
            .options(
                joinedload(Pedido.sector),
                selectinload(Pedido.solicitudes).joinedload(SolicitudComida.persona),
                selectinload(Pedido.solicitudes)
                    .joinedload(SolicitudComida.menu)
                    .joinedload(Menu.tipoMenu),
                selectinload(Pedido.solicitudes).joinedload(SolicitudComida.tipoMenu),
                selectinload(Pedido.solicitudes).joinedload(SolicitudComida.autorizacion),
            )
            .where(Pedido.pedido_id == request_id)
        ).first()


############################## Auxiliares del módulo ##############################

def _iso(valor: datetime | None) -> str | None:
    """Serializa fecha y hora siempre con microsegundos, aunque valgan 0.

    La versión del pedido (ultima_modificacion) viaja como este texto y el servidor la compara como datetime:
    con microsegundos siempre, el cliente devuelve exactamente el mismo instante que recibió.
    """
    return valor.isoformat(timespec="microseconds") if valor else None


def _totales_vacios() -> dict:
    """Estructura de totales en cero para un bloque (pedidas o autorizadas)."""
    return {"total": 0, "regulares": 0, "excepciones": 0, "sin_condicion": 0, "por_comida": {}}


def _clave_condicion(condicion: CondicionSolicitud | None) -> str:
    """Clave del total según la condición; None son los almuerzos de residentes."""
    if condicion == CondicionSolicitud.REGULAR:
        return "regulares"
    if condicion == CondicionSolicitud.EXCEPCION:
        return "excepciones"
    return "sin_condicion"


def _condiciones_solicitud(filtros: dict) -> list:
    """Condiciones SQL sobre las solicitudes según tipo_comida, tipo_menu y condicion.

    Suponen que la consulta ya hace join con Menu y con TipoMenu (por SolicitudComida.tipoMenu_id).
    Se usan igual en el EXISTS del listado y en calcular_totales, para que filtren lo mismo.
    """
    condiciones = []
    if filtros.get("tipo_comida"):
        condiciones.append(Menu.tipoComida == filtros["tipo_comida"])
    if filtros.get("tipo_menu"):
        condiciones.append(TipoMenu.tipo == filtros["tipo_menu"])
    if filtros.get("condicion"):
        condiciones.append(SolicitudComida.condicion == filtros["condicion"])
    return condiciones
    

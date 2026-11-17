from src.core.database import db
from src.core.modelos.pedidos.pedido import Pedido
from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
from src.core.modelos.solicitudes.menu import Menu
from src.core.modelos.autorizaciones.autorizacion import Autorizacion
from src.core.modelos.entregas.entrega import Entrega
from src.core.modelos.personas.persona import Persona
from src.core.modelos.personas.tipoPersona import TipoPersona
from src.core.enums.solicitud_enum import CondicionSolicitud, EstadoSolicitud
from src.core.excepciones.excepciones import ValidationError
from datetime import datetime
from src.core.services.sectorService import SectorService
from src.core.services.generalSettingsService import generalSettingsService
from sqlalchemy import or_, select, func, case, distinct, literal


def parsear_fecha(valor, nombrecampo):
    """ve si vino un valor, sino devuelve None, en caso de que haya valor lo pasa al formato de fecha adecuado y si no tiene ese formato devuelve error"""
    if valor is None or str(valor).strip() == '':
        return None
    try:
        return datetime.strptime(str(valor).strip(), "%Y-%m-%d").date()
    except ValueError:
        raise ValidationError(f"La '{nombrecampo}' tiene un formato inválido (formato valido: AAAA-MM-DD).")


def verificar_orden_fechas(fecha_desde, fecha_hasta):
    """Verifica que la decha desde no sea posterior a la fecha hasta"""
    if fecha_hasta and fecha_desde and fecha_desde > fecha_hasta:
        raise ValidationError("La fecha 'Desde' no puede ser posterior a la fecha 'Hasta'.")


def parsear_estado_solicitud(valor, opciones: list, nombre_campo: str = "estado"):
    """Valida que valor pertenezca a un conjunto de opciones permitidas"""
    if valor is None or str(valor).strip() == "":
        return None
    valor_str = str(valor).strip()
    opciones_normalizadas = [str(op).strip().upper() for op in opciones]
    if valor_str.upper() not in opciones_normalizadas:
        opciones_visibles = ", ".join(str(op) for op in opciones)
        raise ValidationError(f"El {nombre_campo} '{valor_str}' no es válido. Opciones permitidas: {opciones_visibles}.")
    try:
        return EstadoSolicitud[valor_str.upper()]
    except KeyError:
        raise ValidationError(f"El estado de solicitud '{valor_str}' no es válido.")


def validar_filtro_select(valor: str | None, opciones: list[str], nombre_campo: str, default: str | None = None):
    """Valida que un valor pertenezca a una lista de opciones permitidas.
    Si es None o string vacío, retorna default.
    Si no coincide con las opciones, lanza ValueError."""
    if valor is not None:
        valor_limpio = str(valor).strip().upper()
        if not valor_limpio:
            return default
        mapa_opciones = {str(op).strip().upper(): op for op in opciones}
        if valor_limpio not in mapa_opciones:
            opciones_str = ", ".join(str(op) for op in opciones)
            raise ValidationError(f"El {nombre_campo} '{valor}' no es válido. Opciones permitidas: {opciones_str}.")
        return mapa_opciones[valor_limpio]
    return default


def aplicar_filtro_condicion(consulta, condicion, es_residente):
    """Aplica el filtro opcional de condición a la consulta de SQLAlchemy excluyendo a los residentes."""
    if condicion and str(condicion).strip().upper() != "TODAS":
        cond_str = str(condicion).strip()
        if cond_str == "Regular":
            consulta = consulta.where(~es_residente & (SolicitudComida.condicion == CondicionSolicitud.REGULAR))
        elif cond_str in ["Excepción", "Excepcion"]:
            consulta = consulta.where(~es_residente & (SolicitudComida.condicion == CondicionSolicitud.EXCEPCION))
    return consulta


class SummaryService:
    @staticmethod
    def _obtener_sector_residentes():
        """Devuelve (sector_id, nombre) del sector marcado con es_residentes=True (o por nombre), o (None, 'Residentes')."""
        try:
            sectores = SectorService.get_sectors()
            lista_s = sectores.get("sectores", []) if isinstance(sectores, dict) else (sectores or [])
            for s in lista_s:
                es_res = getattr(s, "es_residentes", None)
                if es_res is None and isinstance(s, dict):
                    es_res = s.get("es_residentes")
                s_nomb = getattr(s, "nomb", getattr(s, "nombre", None)) or (s.get("nombre") if isinstance(s, dict) else None)
                if es_res or (s_nomb and "residente" in str(s_nomb).strip().lower()):
                    s_id = getattr(s, "sector_id", None) or (s.get("sector_id") if isinstance(s, dict) else None)
                    return s_id, (s_nomb or "Residentes")
        except Exception:
            pass
        return None, "Residentes"

    @staticmethod
    def _obtener_columna_sector(es_residente):
        """Agrupa por sector enviando siempre las solicitudes de residentes al sector de residentes."""
        res_sector_id, _ = SummaryService._obtener_sector_residentes()
        if res_sector_id is not None:
            return case(
                (es_residente, res_sector_id),
                else_=func.coalesce(Pedido.sector_id, res_sector_id)
            )
        return case(
            (es_residente, literal("Residentes")),
            else_=func.coalesce(func.cast(Pedido.sector_id, db.String), literal("Residentes"))
        )

    @staticmethod
    def _aplicar_filtro_sector(consulta, sector_filtro, es_residente):
        """Filtra por sector; las solicitudes de residentes pertenecen al sector Residentes."""
        if not sector_filtro:
            return consulta

        res_sector_id, _ = SummaryService._obtener_sector_residentes()
        if res_sector_id is not None and str(sector_filtro) == str(res_sector_id):
            return consulta.where(
                or_(
                    es_residente,
                    Pedido.sector_id == sector_filtro
                )
            )
        return consulta.where(
            (Pedido.sector_id == sector_filtro) & (~es_residente)
        )

    @staticmethod
    def _mapear_nombre_grupo(filas, agrupamiento):
        """
        Convierte los IDs numéricos de la columna 'grupo' a sus nombres legibles
        (Sectores, Tipos de Menú, Enums y Fechas) para las exportaciones.
        """
        criterio = str(agrupamiento).strip().lower() if agrupamiento else "sector"

        sectores_map = {}
        menus_map = {}

        if criterio == "tipo_menu":
            try:
                tipos_menu = generalSettingsService.get_paginated_menu_types()
                if isinstance(tipos_menu, dict) and "tipos_menu" in tipos_menu:
                    lista_m = tipos_menu["tipos_menu"]
                elif isinstance(tipos_menu, dict) and "menu_types" in tipos_menu:
                    lista_m = tipos_menu["menu_types"]
                elif hasattr(tipos_menu, "menu_types"):
                    lista_m = tipos_menu.menu_types
                elif isinstance(tipos_menu, list):
                    lista_m = tipos_menu
                else:
                    lista_m = []

                for tm in lista_m:
                    tm_id = getattr(tm, "tipo_menu_id", getattr(tm, "id", None)) or (tm.get("id") if isinstance(tm, dict) else None)
                    tm_nomb = getattr(tm, "nombre", None) or (tm.get("nombre") if isinstance(tm, dict) else None)
                    if not tm_nomb and hasattr(tm, "tipo"):
                        tipo_val = getattr(tm, "tipo")
                        tm_nomb = getattr(tipo_val, "value", str(tipo_val))

                    if tm_id is not None and tm_nomb:
                        menus_map[str(tm_id)] = str(tm_nomb)
            except Exception:
                pass

        elif criterio == "sector":
            try:
                sectores = SectorService.get_sectors()
                lista_s = sectores.get("sectores", []) if isinstance(sectores, dict) else (sectores or [])
                for s in lista_s:
                    s_id = getattr(s, "sector_id", None) or (s.get("sector_id") if isinstance(s, dict) else None)
                    s_nomb = getattr(s, "nomb", getattr(s, "nombre", None)) or (s.get("nombre") if isinstance(s, dict) else None)
                    if s_id is not None and s_nomb:
                        sectores_map[str(s_id)] = str(s_nomb)
            except Exception:
                pass

        filas_procesadas = []
        _, nombre_residentes = SummaryService._obtener_sector_residentes()

        for fila in filas:
            fila_lista = list(fila)
            grupo_val = fila_lista[0]

            if criterio == "sector":
                if grupo_val is None or str(grupo_val).strip().lower() == "residentes":
                    fila_lista[0] = nombre_residentes
                else:
                    fila_lista[0] = sectores_map.get(str(grupo_val), str(grupo_val))
            elif grupo_val is None:
                fila_lista[0] = "Sin especificar"
            elif criterio == "tipo_menu":
                fila_lista[0] = menus_map.get(str(grupo_val), str(grupo_val))
            elif hasattr(grupo_val, "value"):
                fila_lista[0] = grupo_val.value
            elif hasattr(grupo_val, "strftime"):
                fila_lista[0] = grupo_val.strftime('%d/%m/%Y')
            else:
                fila_lista[0] = str(grupo_val).capitalize()

            filas_procesadas.append(fila_lista)

        return filas_procesadas

    @staticmethod
    def procesar_filtros_comunes(agrupamiento, filters, mapa_agrupamiento, formato=None):
        """Valida y parsea las fechas, tipos de comida, condición y agrupamiento compartidos."""
        if filters is None:
            filters = {}

        fecha_desde = parsear_fecha(filters.get('fecha_desde'), "Fecha 'Desde'")
        fecha_hasta = parsear_fecha(filters.get('fecha_hasta'), "Fecha 'Hasta'")

        if formato in ["csv", "xlsx", "pdf"] and (not fecha_desde or not fecha_hasta):
            raise ValidationError("El rango de fechas (fecha_desde y fecha_hasta) es obligatorio para exportar reportes.")

        verificar_orden_fechas(fecha_desde, fecha_hasta)

        if agrupamiento and agrupamiento not in mapa_agrupamiento:
            raise ValidationError(f"El criterio de agrupamiento '{agrupamiento}' no es válido.")

        opciones_cond = ["Regular", "Excepción", "Todas"]
        condicion = validar_filtro_select(valor=filters.get("condicion"), opciones=opciones_cond, nombre_campo="condición de solicitud", default=None)

        opciones_comida = ["Desayuno", "Almuerzo", "Merienda", "Cena"]
        tipo_comida = validar_filtro_select(valor=filters.get("tipo_comida"), opciones=opciones_comida, nombre_campo="tipo de comida", default=None)

        columna_agrupamiento = mapa_agrupamiento.get(agrupamiento, mapa_agrupamiento["sector"])

        return {
            "fecha_desde": fecha_desde,
            "fecha_hasta": fecha_hasta,
            "condicion": condicion,
            "tipo_comida": tipo_comida,
            "columna_agrupamiento": columna_agrupamiento
        }

    @staticmethod
    def ejecutar_consulta_resumen(consulta, page=1, per_page=25, formato=None, nombre_entidad="resumen", agrupamiento=None):
        """Ejecuta la consulta. Devuelve lista procesada con nombres en lugar de IDs si es CSV o dict paginado."""
        if formato in ["csv", "xlsx", "pdf"]:
            filas_crudas = db.session.execute(consulta).all()
            return SummaryService._mapear_nombre_grupo(filas_crudas, agrupamiento)

        page = max(page or 1, 1)
        per_page = min(max(per_page or 25, 1), 25)

        try:
            consulta_total = select(func.count()).select_from(consulta.subquery())
            total = db.session.execute(consulta_total).scalar_one()
            consulta_paginada = consulta.offset((page - 1) * per_page).limit(per_page)
            filas = db.session.execute(consulta_paginada).all()
        except Exception as exc:
            raise ValueError(f"Error al obtener el {nombre_entidad}: {str(exc)}")

        total_paginas = ((total + per_page - 1) // per_page if total > 0 else 1)
        return {
            "total": total,
            "pages": total_paginas,
            "current_page": page,
            "resumen": filas,
        }

    @staticmethod
    def get_requests_summary(agrupamiento=None, filters=None, page=1, per_page=25, formato=None):
        """Obtiene el resumen de solicitudes (paginado en JSON o completo para CSV)."""
        if filters is None:
            filters = {}

        es_residente = (TipoPersona.TipoPersona == "Residente")
        columna_sector = SummaryService._obtener_columna_sector(es_residente)

        mapa_agrupamiento = {
            "sector": columna_sector,
            "tipo_comida": Menu.tipoComida,
            "tipo_menu": SolicitudComida.tipoMenu_id,
            "dia": func.date_trunc('day', Pedido.Fecha),
            "mes": func.date_trunc('month', Pedido.Fecha),
            "semana": func.date_trunc('week', Pedido.Fecha),
            "condicion": SolicitudComida.condicion
        }

        parsed = SummaryService.procesar_filtros_comunes(agrupamiento, filters, mapa_agrupamiento, formato=formato)

        estados_posibles = ['Pendiente', 'Autorizada', 'Rechazada', 'Entregada']
        estado_filtro = parsear_estado_solicitud(filters.get("estado"), opciones=estados_posibles, nombre_campo="estado de solicitud")

        solicitud_regular = case(
            (~es_residente & (SolicitudComida.condicion == CondicionSolicitud.REGULAR), SolicitudComida.solicitud_id),
            else_=None
        )
        solicitud_excepcion = case(
            (~es_residente & (SolicitudComida.condicion == CondicionSolicitud.EXCEPCION), SolicitudComida.solicitud_id),
            else_=None
        )
        solicitud_residente = case(
            (es_residente, SolicitudComida.solicitud_id),
            else_=None
        )

        consulta = (
            select(
                parsed["columna_agrupamiento"].label('grupo'),
                func.count(solicitud_regular).label('total_regulares'),
                func.count(solicitud_excepcion).label('total_excepciones'),
                func.count(solicitud_residente).label('total_residentes'),
                func.count(SolicitudComida.solicitud_id).label('total_solicitudes')
            )
            .select_from(Pedido)
            .join(SolicitudComida, Pedido.pedido_id == SolicitudComida.pedido_id)
            .join(Menu, SolicitudComida.menu_id == Menu.menu_id)
            .join(Persona, SolicitudComida.persona_dni == Persona.dni)
            .join(TipoPersona, Persona.tipo_id == TipoPersona.tipo_persona_id)
        )

        if parsed["fecha_desde"]:
            consulta = consulta.where(Pedido.Fecha >= parsed["fecha_desde"])
        if parsed["fecha_hasta"]:
            consulta = consulta.where(Pedido.Fecha <= parsed["fecha_hasta"])
        if filters.get("sector"):
            consulta = SummaryService._aplicar_filtro_sector(consulta, filters.get("sector"), es_residente)
        if parsed["tipo_comida"]:
            consulta = consulta.where(Menu.tipoComida == parsed["tipo_comida"])
        if estado_filtro:
            consulta = consulta.where(SolicitudComida.estado == estado_filtro)
        if filters.get("tipo_menu"):
            consulta = consulta.where(SolicitudComida.tipoMenu_id == filters["tipo_menu"])

        consulta = aplicar_filtro_condicion(consulta, parsed["condicion"], es_residente)
        consulta = consulta.group_by(parsed["columna_agrupamiento"])
        if agrupamiento in ["dia", "semana", "mes"]:
            consulta = consulta.order_by(parsed["columna_agrupamiento"].asc())

        return SummaryService.ejecutar_consulta_resumen(consulta, page=page, per_page=per_page, formato=formato, nombre_entidad="resumen de solicitudes", agrupamiento=agrupamiento)

    @staticmethod
    def get_authorizations_summary(agrupamiento=None, filters=None, page=1, per_page=25, formato=None):
        """Obtiene el resumen de autorizaciones (paginado en JSON o completo para CSV)."""
        if filters is None:
            filters = {}

        es_residente = (TipoPersona.TipoPersona == "Residente")
        columna_sector = SummaryService._obtener_columna_sector(es_residente)

        mapa_agrupamiento = {
            "sector": columna_sector,
            "tipo_comida": Menu.tipoComida,
            "tipo_menu": SolicitudComida.tipoMenu_id,
            "dia": func.date_trunc('day', Pedido.Fecha),
            "mes": func.date_trunc('month', Pedido.Fecha),
            "semana": func.date_trunc('week', Pedido.Fecha),
            "condicion": SolicitudComida.condicion
        }

        parsed = SummaryService.procesar_filtros_comunes(agrupamiento, filters, mapa_agrupamiento, formato=formato)

        estados_posibles = ["Pendiente", "Autorizada", "Rechazada", "Entregada"]
        estado_filtro = parsear_estado_solicitud(filters.get("estado"), opciones=estados_posibles, nombre_campo="estado de solicitud")

        es_autorizada = SolicitudComida.estado.in_([EstadoSolicitud.AUTORIZADA, EstadoSolicitud.ENTREGADA])

        total_pedidos = func.count(distinct(SolicitudComida.solicitud_id)).label('total_pedidos')
        condicion_autorizada = case((es_autorizada, SolicitudComida.solicitud_id), else_=None)
        total_autorizados = func.count(distinct(condicion_autorizada)).label('total_autorizados')
        diferencia = (total_pedidos - total_autorizados).label('diferencia')

        aut_regular = case((~es_residente & (SolicitudComida.condicion == CondicionSolicitud.REGULAR) & es_autorizada, SolicitudComida.solicitud_id), else_=None)
        aut_excepcion = case((~es_residente & (SolicitudComida.condicion == CondicionSolicitud.EXCEPCION) & es_autorizada, SolicitudComida.solicitud_id), else_=None)
        aut_residente = case((es_residente & es_autorizada, SolicitudComida.solicitud_id), else_=None)

        consulta = (
            select(
                parsed["columna_agrupamiento"].label('grupo'),
                total_pedidos,
                total_autorizados,
                diferencia,
                func.count(distinct(aut_regular)).label('autorizados_regulares'),
                func.count(distinct(aut_excepcion)).label('autorizados_excepciones'),
                func.count(distinct(aut_residente)).label('autorizados_residentes')
            )
            .select_from(SolicitudComida)
            .outerjoin(Autorizacion, SolicitudComida.autorizacion_id == Autorizacion.autorizacion_id)
            .join(Pedido, SolicitudComida.pedido_id == Pedido.pedido_id)
            .join(Menu, SolicitudComida.menu_id == Menu.menu_id)
            .join(Persona, SolicitudComida.persona_dni == Persona.dni)
            .join(TipoPersona, Persona.tipo_id == TipoPersona.tipo_persona_id)
        )

        if parsed["fecha_desde"]:
            consulta = consulta.where(Pedido.Fecha >= parsed["fecha_desde"])
        if parsed["fecha_hasta"]:
            consulta = consulta.where(Pedido.Fecha <= parsed["fecha_hasta"])
        if filters.get("sector"):
            consulta = SummaryService._aplicar_filtro_sector(consulta, filters.get("sector"), es_residente)
        if parsed["tipo_comida"]:
            consulta = consulta.where(Menu.tipoComida == parsed["tipo_comida"])
        if estado_filtro:
            consulta = consulta.where(SolicitudComida.estado == estado_filtro)
        if filters.get("tipo_menu"):
            consulta = consulta.where(SolicitudComida.tipoMenu_id == filters["tipo_menu"])

        consulta = aplicar_filtro_condicion(consulta, parsed["condicion"], es_residente)
        consulta = consulta.group_by(parsed["columna_agrupamiento"])
        if agrupamiento in ["dia", "semana", "mes"]:
            consulta = consulta.order_by(parsed["columna_agrupamiento"].asc())

        if parsed["condicion"] and parsed["condicion"].upper() != "TODAS":
            consulta = consulta.having(func.count(distinct(SolicitudComida.solicitud_id)) > 0)

        return SummaryService.ejecutar_consulta_resumen(consulta, page=page, per_page=per_page, formato=formato, nombre_entidad="resumen de autorizaciones", agrupamiento=agrupamiento)

    @staticmethod
    def get_deliveries_summary(agrupamiento=None, filters=None, page=1, per_page=25, formato=None):
        """Obtiene el resumen de entregas (paginado en JSON o completo para CSV)."""
        if filters is None:
            filters = {}

        es_residente = (TipoPersona.TipoPersona == "Residente")
        columna_sector = SummaryService._obtener_columna_sector(es_residente)

        mapa_agrupamiento = {
            "sector": columna_sector,
            "tipo_comida": Menu.tipoComida,
            "tipo_menu": SolicitudComida.tipoMenu_id,
            "dia": func.date_trunc('day', Autorizacion.fechahora),
            "mes": func.date_trunc('month', Autorizacion.fechahora),
            "semana": func.date_trunc('week', Autorizacion.fechahora),
            "condicion": SolicitudComida.condicion
        }

        parsed = SummaryService.procesar_filtros_comunes(agrupamiento, filters, mapa_agrupamiento, formato=formato)

        estados_entregas = ["Autorizada", "Entregada"]
        estado_filtro = validar_filtro_select(valor=filters.get("estado"), opciones=estados_entregas, nombre_campo="estado de entrega", default=None)

        es_entregada = (
            (SolicitudComida.estado == EstadoSolicitud.ENTREGADA) |
            ((SolicitudComida.estado == EstadoSolicitud.AUTORIZADA) & (Entrega.entrega_id.isnot(None)))
        )

        condicion_entregada = case((es_entregada, SolicitudComida.solicitud_id), else_=None)
        total_entregas = func.count(func.distinct(condicion_entregada)).label('total_entregas')

        es_autorizada = SolicitudComida.estado.in_([EstadoSolicitud.AUTORIZADA, EstadoSolicitud.ENTREGADA])
        condicion_autorizada = case((es_autorizada, SolicitudComida.solicitud_id), else_=None)
        total_autorizados = func.count(func.distinct(condicion_autorizada)).label('total_autorizados')
        diferencia = (total_autorizados - total_entregas).label('diferencia')

        ent_regular = case((~es_residente & (SolicitudComida.condicion == CondicionSolicitud.REGULAR) & es_entregada, SolicitudComida.solicitud_id), else_=None)
        ent_excepcion = case((~es_residente & (SolicitudComida.condicion == CondicionSolicitud.EXCEPCION) & es_entregada, SolicitudComida.solicitud_id), else_=None)
        ent_residente = case((es_residente & es_entregada, SolicitudComida.solicitud_id), else_=None)

        consulta = (
            select(
                parsed["columna_agrupamiento"].label('grupo'),
                total_autorizados,
                total_entregas,
                diferencia,
                func.count(func.distinct(ent_regular)).label('entregas_regulares'),
                func.count(func.distinct(ent_excepcion)).label('entregas_excepciones'),
                func.count(func.distinct(ent_residente)).label('entregas_residentes')
            )
            .select_from(SolicitudComida)
            .join(Pedido, SolicitudComida.pedido_id == Pedido.pedido_id)
            .join(Menu, SolicitudComida.menu_id == Menu.menu_id)
            .join(Autorizacion, Pedido.pedido_id == Autorizacion.pedido_id)
            .outerjoin(Entrega, Autorizacion.autorizacion_id == Entrega.autorizacion_id)
            .join(Persona, SolicitudComida.persona_dni == Persona.dni)
            .join(TipoPersona, Persona.tipo_id == TipoPersona.tipo_persona_id)
        )

        if parsed["fecha_desde"]:
            consulta = consulta.where(Autorizacion.fechahora >= parsed["fecha_desde"])
        if parsed["fecha_hasta"]:
            consulta = consulta.where(Autorizacion.fechahora <= parsed["fecha_hasta"])
        if filters.get("sector"):
            consulta = SummaryService._aplicar_filtro_sector(consulta, filters.get("sector"), es_residente)
        if parsed["tipo_comida"]:
            consulta = consulta.where(Menu.tipoComida == parsed["tipo_comida"])

        if estado_filtro:
            estado_str = str(estado_filtro).strip().lower()
            if estado_str == "entregada":
                consulta = consulta.where(
                    (SolicitudComida.estado == EstadoSolicitud.ENTREGADA) |
                    ((SolicitudComida.estado == EstadoSolicitud.AUTORIZADA) & (Entrega.entrega_id.isnot(None)))
                )
            elif estado_str == "autorizada":
                consulta = consulta.where(
                    SolicitudComida.estado.in_([EstadoSolicitud.AUTORIZADA, EstadoSolicitud.ENTREGADA])
                )
        else:
            consulta = consulta.where(SolicitudComida.estado != EstadoSolicitud.PENDIENTE)

        if filters.get("tipo_menu"):
            consulta = consulta.where(SolicitudComida.tipoMenu_id == filters["tipo_menu"])

        consulta = aplicar_filtro_condicion(consulta, parsed["condicion"], es_residente)
        consulta = consulta.group_by(parsed["columna_agrupamiento"])
        if agrupamiento in ["dia", "semana", "mes"]:
            consulta = consulta.order_by(parsed["columna_agrupamiento"].asc())

        if parsed["condicion"] and parsed["condicion"].upper() != "TODAS":
            consulta = consulta.having(func.count(distinct(SolicitudComida.solicitud_id)) > 0)

        return SummaryService.ejecutar_consulta_resumen(consulta, page=page, per_page=per_page, formato=formato, nombre_entidad="resumen de entregas", agrupamiento=agrupamiento)
    
    @staticmethod
    def get_general_comparison_summary(agrupamiento=None, filters=None, page=1, per_page=25, formato=None):
        """Obtiene la comparativa consolidada: pedidas (regulares/excepción/residentes), autorizadas, entregadas y diferencias."""
        if filters is None:
            filters = {}

        es_residente = (TipoPersona.TipoPersona == "Residente")
        columna_sector = SummaryService._obtener_columna_sector(es_residente)

        mapa_agrupamiento = {
            "sector": columna_sector,
            "tipo_comida": Menu.tipoComida,
            "tipo_menu": SolicitudComida.tipoMenu_id,
            "dia": func.date_trunc('day', Pedido.Fecha),
            "mes": func.date_trunc('month', Pedido.Fecha),
            "semana": func.date_trunc('week', Pedido.Fecha),
            "condicion": SolicitudComida.condicion
        }

        parsed = SummaryService.procesar_filtros_comunes(agrupamiento, filters, mapa_agrupamiento, formato=formato)

        estados_posibles = ["Pendiente", "Autorizada", "Rechazada", "Entregada"]
        estado_filtro = parsear_estado_solicitud(filters.get("estado"), opciones=estados_posibles, nombre_campo="estado de solicitud")

        es_autorizada = SolicitudComida.estado.in_([EstadoSolicitud.AUTORIZADA, EstadoSolicitud.ENTREGADA])
        es_entregada = (
            (SolicitudComida.estado == EstadoSolicitud.ENTREGADA) |
            ((SolicitudComida.estado == EstadoSolicitud.AUTORIZADA) & (Entrega.entrega_id.isnot(None)))
        )

        pedidas_regulares = func.count(distinct(case((~es_residente & (SolicitudComida.condicion == CondicionSolicitud.REGULAR), SolicitudComida.solicitud_id), else_=None))).label('pedidas_regulares')
        pedidas_excepciones = func.count(distinct(case((~es_residente & (SolicitudComida.condicion == CondicionSolicitud.EXCEPCION), SolicitudComida.solicitud_id), else_=None))).label('pedidas_excepciones')
        pedidas_residentes = func.count(distinct(case((es_residente, SolicitudComida.solicitud_id), else_=None))).label('pedidas_residentes')
        total_pedidas = func.count(distinct(SolicitudComida.solicitud_id)).label('total_pedidas')

        total_autorizadas = func.count(distinct(case((es_autorizada, SolicitudComida.solicitud_id), else_=None))).label('total_autorizadas')
        total_entregadas = func.count(distinct(case((es_entregada, SolicitudComida.solicitud_id), else_=None))).label('total_entregadas')

        dif_pedidas_autorizadas = (total_pedidas - total_autorizadas).label('dif_pedidas_autorizadas')
        dif_autorizadas_entregadas = (total_autorizadas - total_entregadas).label('dif_autorizadas_entregadas')

        consulta = (
            select(parsed["columna_agrupamiento"].label('grupo'),pedidas_regulares,pedidas_excepciones,pedidas_residentes,total_pedidas,
                total_autorizadas,dif_pedidas_autorizadas,total_entregadas,dif_autorizadas_entregadas
            )
            .select_from(SolicitudComida)
            .join(Pedido, SolicitudComida.pedido_id == Pedido.pedido_id)
            .join(Menu, SolicitudComida.menu_id == Menu.menu_id)
            .outerjoin(Autorizacion, SolicitudComida.autorizacion_id == Autorizacion.autorizacion_id)
            .outerjoin(Entrega, Autorizacion.autorizacion_id == Entrega.autorizacion_id)
            .join(Persona, SolicitudComida.persona_dni == Persona.dni)
            .join(TipoPersona, Persona.tipo_id == TipoPersona.tipo_persona_id)
        )

        if parsed["fecha_desde"]:
            consulta = consulta.where(Pedido.Fecha >= parsed["fecha_desde"])
        if parsed["fecha_hasta"]:
            consulta = consulta.where(Pedido.Fecha <= parsed["fecha_hasta"])
        if filters.get("sector"):
            consulta = SummaryService._aplicar_filtro_sector(consulta, filters.get("sector"), es_residente)
        if parsed["tipo_comida"]:
            consulta = consulta.where(Menu.tipoComida == parsed["tipo_comida"])
        if estado_filtro:
            consulta = consulta.where(SolicitudComida.estado == estado_filtro)
        if filters.get("tipo_menu"):
            consulta = consulta.where(SolicitudComida.tipoMenu_id == filters["tipo_menu"])

        consulta = aplicar_filtro_condicion(consulta, parsed["condicion"], es_residente)
        consulta = consulta.group_by(parsed["columna_agrupamiento"])
        if agrupamiento in ["dia", "semana", "mes"]:
            consulta = consulta.order_by(parsed["columna_agrupamiento"].asc())

        if formato in ["csv", "xlsx", "pdf"]:
            filas_crudas = db.session.execute(consulta).all()
            return SummaryService._mapear_nombre_grupo(filas_crudas, agrupamiento)

        # Totales globales calculados en backend sobre toda la consulta (sin paginar)
        subq = consulta.subquery()
        consulta_totales = select(
            func.count().label('total_grupos'),
            func.coalesce(func.sum(subq.c.pedidas_regulares), 0).label('pedidas_regulares'),
            func.coalesce(func.sum(subq.c.pedidas_excepciones), 0).label('pedidas_excepciones'),
            func.coalesce(func.sum(subq.c.pedidas_residentes), 0).label('pedidas_residentes'),
            func.coalesce(func.sum(subq.c.total_pedidas), 0).label('total_pedidas'),
            func.coalesce(func.sum(subq.c.total_autorizadas), 0).label('total_autorizadas'),
            func.coalesce(func.sum(subq.c.dif_pedidas_autorizadas), 0).label('dif_pedidas_autorizadas'),
            func.coalesce(func.sum(subq.c.total_entregadas), 0).label('total_entregadas'),
            func.coalesce(func.sum(subq.c.dif_autorizadas_entregadas), 0).label('dif_autorizadas_entregadas'),
        )
        totales_row = db.session.execute(consulta_totales).one()._mapping

        page = max(page or 1, 1)
        per_page = min(max(per_page or 25, 1), 25)
        total = totales_row['total_grupos']
        filas = db.session.execute(consulta.offset((page - 1) * per_page).limit(per_page)).all()
        total_paginas = ((total + per_page - 1) // per_page if total > 0 else 1)

        return {
            "total": total,
            "pages": total_paginas,
            "current_page": page,
            "resumen": filas,
            "totales": dict(totales_row)
        }
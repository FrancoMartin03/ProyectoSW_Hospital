from src.core.database import db
from src.core.modelos.pedidos.pedido import Pedido
from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
from src.core.modelos.solicitudes.menu import Menu
from src.core.modelos.autorizaciones.autorizacion import Autorizacion
from src.core.modelos.entregas.entrega import Entrega
from src.core.enums.solicitud_enum import EstadoSolicitud
from src.core.modelos.personas.persona import Persona
from src.core.modelos.personas.tipoPersona import TipoPersona
from src.core.modelos.entregas.entrega import Entrega
from src.core.enums.solicitud_enum import CondicionSolicitud, EstadoSolicitud
from src.core.excepciones.excepciones import ValidationError
from datetime import datetime
from src.core.modelos.personas.persona import Persona
from src.core.modelos.personas.tipoPersona import TipoPersona
from src.core.enums.solicitud_enum import CondicionSolicitud
from src.core.excepciones.excepciones import ValidationError
from sqlalchemy import or_, select, func, case, distinct

def parsear_fecha(valor, nombrecampo):
    """ve si vino un valor, sino devuelve None, en caso de que haya valor lo pasa al formato de fecha adecuado y si no tiene ese formato devuelve error"""
    if valor is None or str(valor).strip() == '':
        return None
    try:
        return datetime.strptime( str(valor).strip(), "%Y-%m-%d").date()
    except ValueError:
        raise ValidationError( f"La '{nombrecampo}' tiene un formato inválido (formato valido: AAAA-MM-DD).")

def verificar_orden_fechas(fecha_desde, fecha_hasta):
    """Verifica que la decha desde no sea posterior a la fecha hasta"""
    if fecha_hasta and fecha_desde and fecha_desde > fecha_hasta:
         raise ValidationError( "La fecha 'Desde' no puede ser posterior a la fecha 'Hasta'.")

def parsear_estado_solicitud(valor, opciones: list, nombre_campo: str="estado"):
    """Valida que valor pertenezca a un conjunto de opciones permitidas"""
    if valor is None or str(valor).strip() == "":
        return None
    valor_str = str(valor).strip()
    #normalizo para comparar con mayusculas
    opciones_normalizadas = [str(op).strip().upper() for op in opciones]
    if valor_str.upper() not in opciones_normalizadas:
        opciones_visibles = ", ".join(str(op) for op in opciones)
        raise ValidationError(f"El {nombre_campo} '{valor_str}' no es válido. Opciones permitidas: {opciones_visibles}.")
    try:
        return EstadoSolicitud[valor_str.upper()]
    except KeyError:
       raise ValueError(f"El estado de solicitud '{valor_str}' no es válido.")
def validar_filtro_select(valor:str | None,opciones: list[str], nombre_campo: str, default: str | None = None):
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
    def procesar_filtros_comunes(agrupamiento, filters, mapa_agrupamiento, formato=None):
        """Valida y parsea las fechas, tipos de comida, condición y agrupamiento compartidos."""
        if filters is None:
            filters = {}

        fecha_desde = parsear_fecha(filters.get('fecha_desde'), "Fecha 'Desde'")
        fecha_hasta = parsear_fecha(filters.get('fecha_hasta'), "Fecha 'Hasta'")
        
        # Obliga a proveer un rango de fechas si se solicita cualquier tipo de exportación de archivo
        if formato in ["csv", "xlsx", "pdf"] and (not fecha_desde or not fecha_hasta):
            raise ValidationError("El rango de fechas (fecha_desde y fecha_hasta) es obligatorio para exportar reportes.")
            
        verificar_orden_fechas(fecha_desde, fecha_hasta)

        if agrupamiento and agrupamiento not in mapa_agrupamiento:
            raise ValidationError(f"El criterio de agrupamiento '{agrupamiento}' no es válido.")

        opciones_cond = ["Regular", "Excepción", "Todas"]
        condicion = validar_filtro_select(valor=filters.get("condicion"), opciones=opciones_cond, nombre_campo="condición de solicitud", default=None)

        opciones_comida = ["Desayuno", "Almuerzo", "Merienda", "Cena"]
        tipo_comida = validar_filtro_select(valor=filters.get("tipo_comida"), opciones=opciones_comida, nombre_campo="tipo de comida", default=None)

        columna_agrupamiento = mapa_agrupamiento.get(agrupamiento, Pedido.sector_id)

        return {
            "fecha_desde": fecha_desde,
            "fecha_hasta": fecha_hasta,
            "condicion": condicion,
            "tipo_comida": tipo_comida,
            "columna_agrupamiento": columna_agrupamiento
        }
    
    @staticmethod
    def ejecutar_consulta_resumen(consulta, page=1, per_page=25, formato=None, nombre_entidad="resumen"):
        """Ejecuta la consulta enviada. Retorna lista completa si se solicita un formato de archivo o dict paginado si es JSON."""
        if formato in ["csv", "xlsx", "pdf"]:
            return db.session.execute(consulta).all()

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

        mapa_agrupamiento = {
            "sector": Pedido.sector_id,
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

        es_residente = (TipoPersona.TipoPersona == "Residente")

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
            consulta = consulta.where(Pedido.sector_id == filters["sector"])
        if parsed["tipo_comida"]:
            consulta = consulta.where(Menu.tipoComida == parsed["tipo_comida"])
        if estado_filtro:
            consulta = consulta.where(SolicitudComida.estado == estado_filtro)
        if filters.get("tipo_menu"):
            consulta = consulta.where(SolicitudComida.tipoMenu_id == filters["tipo_menu"])

        consulta = aplicar_filtro_condicion(consulta, parsed["condicion"], es_residente)
        consulta = consulta.group_by(parsed["columna_agrupamiento"])

        return SummaryService.ejecutar_consulta_resumen(consulta, page=page, per_page=per_page, formato=formato, nombre_entidad="resumen de solicitudes")
        
    @staticmethod
    def get_authorizations_summary(agrupamiento=None, filters=None, page=1, per_page=25, formato=None):
        """Obtiene el resumen de autorizaciones (paginado en JSON o completo para CSV)."""
        if filters is None:
            filters = {}

        mapa_agrupamiento = {
            "sector": Pedido.sector_id,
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

        es_residente = (TipoPersona.TipoPersona == "Residente")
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
            consulta = consulta.where(Pedido.sector_id == filters["sector"])
        if parsed["tipo_comida"]:
            consulta = consulta.where(Menu.tipoComida == parsed["tipo_comida"])
        if estado_filtro:
            consulta = consulta.where(SolicitudComida.estado == estado_filtro)
        if filters.get("tipo_menu"):
            consulta = consulta.where(SolicitudComida.tipoMenu_id == filters["tipo_menu"])

        consulta = aplicar_filtro_condicion(consulta, parsed["condicion"], es_residente)
        consulta = consulta.group_by(parsed["columna_agrupamiento"])

        if parsed["condicion"] and parsed["condicion"].upper() != "TODAS":
            consulta = consulta.having(func.count(distinct(SolicitudComida.solicitud_id)) > 0)

        return SummaryService.ejecutar_consulta_resumen(consulta, page=page, per_page=per_page, formato=formato, nombre_entidad="resumen de autorizaciones")
    @staticmethod
    def get_deliveries_summary(agrupamiento=None, filters=None, page=1, per_page=25, formato=None):
        """Obtiene el resumen de entregas (paginado en JSON o completo para CSV)."""
        if filters is None:
            filters = {}

        mapa_agrupamiento = {
            "sector": Pedido.sector_id,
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

        es_residente = (TipoPersona.TipoPersona == "Residente")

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
            consulta = consulta.where(Pedido.sector_id == filters["sector"])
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

        if parsed["condicion"] and parsed["condicion"].upper() != "TODAS":
            consulta = consulta.having(func.count(distinct(SolicitudComida.solicitud_id)) > 0)

        return SummaryService.ejecutar_consulta_resumen(consulta, page=page, per_page=per_page, formato=formato, nombre_entidad="resumen de entregas")
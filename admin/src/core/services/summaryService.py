<<<<<<< HEAD
from core.database import db
from core.modelos.pedidos.pedido import Pedido
from core.modelos.solicitudes.solicitudComida import SolicitudComida
from core.modelos.solicitudes.menu import Menu
from core.modelos.autorizaciones.autorizacion import Autorizacion
from core.modelos.entregas.entrega import Entrega
from core.enums.solicitud_enum import EstadoSolicitud
=======
from src.core.modelos.personas.persona import Persona
from src.core.database import db
from src.core.modelos.pedidos.pedido import Pedido
from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
from src.core.modelos.solicitudes.menu import Menu
from src.core.modelos.autorizaciones.autorizacion import Autorizacion
from src.core.modelos.personas.tipoPersona import TipoPersona
from src.core.modelos.entregas.entrega import Entrega
from src.core.enums.solicitud_enum import CondicionSolicitud, EstadoSolicitud
from src.core.excepciones.excepciones import ValidationError
>>>>>>> e1a492850812d1495f56b85c42a72d39f62bf3c4
from datetime import datetime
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
    def get_requests_summary(agrupamiento=None, filters=None, page=1, per_page=25):
        """Obtiene un resumen de los pedidos realizados con los filtros, dentro realiza paginacion, se validan los datos pasados en los filtros
         luego se realiza una consilta base y se va armando en base a los filtros que se pasaron.
          Una vez que se finaliza de armar la consulta se la hace a la base de datos y se devuelven los datos obtenidos y de paginacion  """
        if filters is None:
            filters = {}

        page= max(page or 1, 1)
        per_page= min(max(per_page or 25, 1), 25)

        fecha_desde = parsear_fecha(filters.get('fecha_desde'), "Fecha 'Desde'")
        fecha_hasta = parsear_fecha(filters.get('fecha_hasta'), "Fecha 'Hasta'")

        verificar_orden_fechas(fecha_desde,fecha_hasta)
        estados_posibles= ['Pendiente', 'Autorizada', 'Rechazada', 'Entregada']
        estado_filtro=parsear_estado_solicitud(filters.get("estado"),opciones=estados_posibles,nombre_campo="estado de solicitud")

        #mapeo los posibles agrupamientos a las columnas que le corresponden
        mapa_agrupamiento = {
            "sector": Pedido.sector_id,
            "tipo_comida": Menu.tipoComida,
            "tipo_menu": SolicitudComida.tipoMenu_id,
            "dia": func.date_trunc('day',Pedido.Fecha),
            "mes": func.date_trunc('month',Pedido.Fecha),
            "semana": func.date_trunc('week',Pedido.Fecha),
            "condicion": SolicitudComida.condicion
        }
        if agrupamiento and agrupamiento not in mapa_agrupamiento:
            raise ValidationError(f"El criterio de agrupamiento '{agrupamiento}' no es válido.")
        opciones_cond=["Regular", "Excepción","Todas"]
        condicion=validar_filtro_select(valor=filters.get("condicion"),opciones=opciones_cond,nombre_campo="condición de solicitud",default=None)

        opciones_comida = ["Desayuno", "Almuerzo", "Merienda", "Cena"]
        tipo_comida = validar_filtro_select(valor=filters.get("tipo_comida"),opciones=opciones_comida,nombre_campo="tipo de comida",default=None,)
        #si no se agrupo por nada, pongo que se agrupe por sector por defecto
        columna_agrupamiento = mapa_agrupamiento.get(agrupamiento,Pedido.sector_id)
        #para ver si es residente el de la solicitud
        es_residente=(TipoPersona.TipoPersona=="Residente")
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
            select(columna_agrupamiento.label('grupo'), 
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

        #aplica los filtros que se pasan, si existe se une a la consulta como and
        if fecha_desde:
            consulta = consulta.where(Pedido.Fecha >= fecha_desde)
        if fecha_hasta:
            consulta = consulta.where(Pedido.Fecha <= fecha_hasta)
        if filters.get("sector"):
            consulta = consulta.where(Pedido.sector_id== filters["sector"])
        if filters.get("tipo_comida"):
            consulta = consulta.where(Menu.tipoComida== tipo_comida)
        if estado_filtro:
            consulta = consulta.where(SolicitudComida.estado==estado_filtro)
        if filters.get("tipo_menu"):
            consulta = consulta.where(SolicitudComida.tipoMenu_id== filters["tipo_menu"])
        consulta = aplicar_filtro_condicion(consulta, condicion, es_residente)
        consulta= consulta.group_by(columna_agrupamiento)
        
        try:
            consulta_total = select(func.count()).select_from(consulta.subquery())
            total = db.session.execute(consulta_total).scalar_one()
            consulta_paginada = consulta.offset((page - 1) * per_page).limit(per_page)
            filas = db.session.execute(consulta_paginada).all() 
        except Exception as exc:
            raise ValueError("Error al generar el resumen de solicitudes: " + str(exc))
        total_paginas = ((total + per_page - 1) // per_page if total > 0 else 1)
        return {
            "total": total,
            "pages": total_paginas,
            "current_page": page,
            "resumen": filas,
        }
        
    @staticmethod
    def get_authorizations_summary(agrupamiento=None, filters=None, page=1, per_page=25):
        """Obtiene un resumen de las autorizaciones realizadas, con filtros pasados, para estos se realiza una validacion antes de realizar la consulta
        tambien se calcula la paginacion, se calcula la diferencia entre pedidos y autorizados, y se va armando la consulta en base a los filtros pasados, luego se realiza la consulta a la base de datos
        y se devuelven los datos obtenidos"""
        if filters is None:
            filters = {}

        page= max(page or 1, 1)
        per_page= min(max(per_page or 25, 1), 25)

        fecha_desde = parsear_fecha(filters.get('fecha_desde'), "Fecha 'Desde'")
        fecha_hasta = parsear_fecha(filters.get('fecha_hasta'), "Fecha 'Hasta'")
        
        verificar_orden_fechas(fecha_desde,fecha_hasta)
        #aca verifico que el filtro de estado este correcto
        estados_posibles = ["Pendiente", "Autorizada", "Rechazada", "Entregada"]
        estado_filtro = parsear_estado_solicitud(filters.get("estado"),opciones=estados_posibles,nombre_campo="estado de solicitud")

        opciones_comida = ["Desayuno", "Almuerzo", "Merienda", "Cena"]
        tipo_comida = validar_filtro_select(valor=filters.get("tipo_comida"),opciones=opciones_comida,nombre_campo="tipo de comida",default=None)
        mapa_agrupamiento = {
            "sector": Pedido.sector_id,
            "tipo_comida": Menu.tipoComida,
            "tipo_menu": SolicitudComida.tipoMenu_id,
            "dia": func.date_trunc('day', Pedido.Fecha),
            "mes": func.date_trunc('month', Pedido.Fecha),
            "semana": func.date_trunc('week', Pedido.Fecha),
            "condicion": SolicitudComida.condicion
        }
        if agrupamiento and agrupamiento not in mapa_agrupamiento:
            raise ValidationError(f"El criterio de agrupamiento '{agrupamiento}' no es válido.")
        opciones_cond=["Regular", "Excepción","Todas"]
        condicion=validar_filtro_select(valor=filters.get("condicion"),opciones=opciones_cond,nombre_campo="condición de solicitud",default=None)        
        columna_agrupamiento = mapa_agrupamiento.get(agrupamiento, Pedido.sector_id)
        es_residente=(TipoPersona.TipoPersona=="Residente")
        es_autorizada = SolicitudComida.estado.in_([EstadoSolicitud.AUTORIZADA, EstadoSolicitud.ENTREGADA])
        total_pedidos=func.count(distinct(SolicitudComida.solicitud_id)).label('total_pedidos')
        condicion_autorizada = case(
            (es_autorizada, SolicitudComida.solicitud_id),
            else_=None
        )
        total_autorizados=func.count(distinct(condicion_autorizada)).label('total_autorizados')
        diferencia=(total_pedidos-total_autorizados).label('diferencia')
        # Conteo desglosado de Autorizados según condición y tipo de persona
        aut_regular = case(
            (~es_residente & (SolicitudComida.condicion == CondicionSolicitud.REGULAR) & es_autorizada, SolicitudComida.solicitud_id), 
            else_=None
        )
        aut_excepcion = case(
            (~es_residente & (SolicitudComida.condicion == CondicionSolicitud.EXCEPCION) & es_autorizada, SolicitudComida.solicitud_id), 
            else_=None
        )
        aut_residente = case(
            (es_residente & es_autorizada, SolicitudComida.solicitud_id), 
            else_=None
        )
        consulta = (
            select(columna_agrupamiento.label('grupo'), total_pedidos, total_autorizados, diferencia,
                   func.count(distinct(aut_regular)).label('autorizados_regulares'),
                   func.count(distinct(aut_excepcion)).label('autorizados_excepciones'),
                   func.count(distinct(aut_residente)).label('autorizados_residentes')
            )
            .select_from(SolicitudComida)
            .outerjoin(Autorizacion, SolicitudComida.autorizacion_id == Autorizacion.autorizacion_id) #outerjoin para no ignorar los pedidos sin autorizacion
            .join(Pedido, SolicitudComida.pedido_id == Pedido.pedido_id)
            .join(Menu, SolicitudComida.menu_id == Menu.menu_id)
            .join(Persona, SolicitudComida.persona_dni == Persona.dni)
            .join(TipoPersona, Persona.tipo_id == TipoPersona.tipo_persona_id)
            
        )
 
        if fecha_desde:
            consulta = consulta.where(Pedido.Fecha >= fecha_desde)
        if fecha_hasta:
            consulta = consulta.where(Pedido.Fecha <= fecha_hasta)
        if filters.get("sector"):
            consulta = consulta.where(Pedido.sector_id== filters["sector"])
        if filters.get("tipo_comida"):
            consulta = consulta.where(Menu.tipoComida== tipo_comida)
        if estado_filtro:
            consulta = consulta.where(SolicitudComida.estado== estado_filtro)
        if filters.get("tipo_menu"):
            consulta = consulta.where(SolicitudComida.tipoMenu_id== filters["tipo_menu"])
        consulta= aplicar_filtro_condicion(consulta, condicion, es_residente)
        consulta= consulta.group_by(columna_agrupamiento)
        if condicion and condicion.upper() != "TODAS":
            consulta = consulta.having(func.count(distinct(SolicitudComida.solicitud_id)) > 0)
        try:
            consulta_total = select(func.count()).select_from(consulta.subquery())
            total = db.session.execute(consulta_total).scalar_one()
            consulta_paginada = consulta.offset((page - 1) * per_page).limit(per_page)
            filas = db.session.execute(consulta_paginada).all()
        except Exception as exc:
            raise ValueError("Error al obtener el resumen de autorizaciones: "+ str(exc))
        total_paginas = ((total + per_page - 1) // per_page if total > 0 else 1)

        return {
            "total": total,
            "pages": total_paginas,
            "current_page": page,
            "resumen": filas,
        }
    @staticmethod
    def get_deliveries_summary(agrupamiento=None, filters=None, page=1, per_page=25):
        """Obtiene un resumen de las entregas realizadas, con filtros, estos se validan antes de realizar la consulta
         se realiza la paginacion y se va armando la consulta, donde se calcula la diferencia entre autorizados y entregados
         luego se realiza la consulta y se devuelven los datos solicitados """
        if filters is None:
            filters = {}
        page= max(page or 1, 1)
        per_page= min(max(per_page or 25, 1), 25)
        fecha_desde = parsear_fecha(filters.get('fecha_desde'), "Fecha 'Desde'")
        fecha_hasta = parsear_fecha(filters.get('fecha_hasta'), "Fecha 'Hasta'")         
        verificar_orden_fechas(fecha_desde,fecha_hasta)
        opciones_comida = ["Desayuno", "Almuerzo", "Merienda", "Cena"]
        tipo_comida = validar_filtro_select(valor=filters.get("tipo_comida"),opciones=opciones_comida,nombre_campo="tipo de comida",default=None)
        #  Validación de estado
        estados_entregas = ["Autorizada", "Entregada"]
        estado_filtro = validar_filtro_select(valor=filters.get("estado"),opciones=estados_entregas,nombre_campo="estado de entrega",default=None)
        mapa_agrupamiento = {
            "sector": Pedido.sector_id,
            "tipo_comida": Menu.tipoComida,
            "tipo_menu": SolicitudComida.tipoMenu_id,
            "dia": func.date_trunc('day', Autorizacion.fechahora),
            "mes": func.date_trunc('month', Autorizacion.fechahora),
            "semana": func.date_trunc('week', Autorizacion.fechahora),
            "condicion": SolicitudComida.condicion
        }
        if agrupamiento and agrupamiento not in mapa_agrupamiento:
            raise ValidationError(f"El criterio de agrupamiento '{agrupamiento}' no es válido.")
        opciones_cond = ["Regular", "Excepción", "Todas"]
        condicion = validar_filtro_select(valor=filters.get("condicion"), opciones=opciones_cond, nombre_campo="condición de solicitud", default=None)
        columna_agrupamiento = mapa_agrupamiento.get(agrupamiento, Pedido.sector_id)
        es_residente = (TipoPersona.TipoPersona == "Residente")
        # Expresión booleana para verificar entregas efectivas
        es_entregada = ((SolicitudComida.estado == EstadoSolicitud.ENTREGADA) |((SolicitudComida.estado == EstadoSolicitud.AUTORIZADA) & (Entrega.entrega_id.isnot(None))))

        condicion_entregada = case(
            (es_entregada,SolicitudComida.solicitud_id),
            else_=None
        )
        total_entregas=func.count(func.distinct(condicion_entregada)).label('total_entregas')
        es_autorizada = SolicitudComida.estado.in_([EstadoSolicitud.AUTORIZADA, EstadoSolicitud.ENTREGADA])
        condicion_autorizada = case(
            (es_autorizada, SolicitudComida.solicitud_id),
            else_=None
        )
        total_autorizados=func.count(func.distinct(condicion_autorizada)).label('total_autorizados')
        diferencia=(total_autorizados - total_entregas).label('diferencia')

        # Conteo desglosado de Entregas según condición y tipo de persona
        ent_regular = case((~es_residente & (SolicitudComida.condicion == CondicionSolicitud.REGULAR) & es_entregada, SolicitudComida.solicitud_id),else_=None)
        ent_excepcion = case((~es_residente & (SolicitudComida.condicion == CondicionSolicitud.EXCEPCION) & es_entregada, SolicitudComida.solicitud_id),else_=None)
        ent_residente = case((es_residente & es_entregada, SolicitudComida.solicitud_id),else_=None)

        consulta = (
            select(columna_agrupamiento.label('grupo'),total_autorizados,total_entregas,diferencia,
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

        if fecha_desde:
            consulta = consulta.where(Autorizacion.fechahora >= fecha_desde)
        if fecha_hasta:
            consulta = consulta.where(Autorizacion.fechahora <= fecha_hasta)
        if filters.get("sector"):
            consulta = consulta.where(Pedido.sector_id== filters["sector"])
        if filters.get("tipo_comida"):
            consulta = consulta.where(Menu.tipoComida== tipo_comida)
        
        estado_filtro = filters.get("estado")
        if estado_filtro:
            estado_str = str(estado_filtro).strip().lower()

            if estado_str == "entregada":
                # Solo las que efectivamente se entregaron
                consulta = consulta.where(
                    (SolicitudComida.estado == EstadoSolicitud.ENTREGADA) |
                    ((SolicitudComida.estado == EstadoSolicitud.AUTORIZADA) & (Entrega.entrega_id.isnot(None)))
                )

            elif estado_str == "autorizada":
                # Todas las aprobadas (incluye las entregadas o por retirar)
                consulta = consulta.where(
                    SolicitudComida.estado.in_([EstadoSolicitud.AUTORIZADA,EstadoSolicitud.ENTREGADA])
                )
        else:# Por defecto (Todos)
            consulta = consulta.where(SolicitudComida.estado != EstadoSolicitud.PENDIENTE)
        if filters.get("tipo_menu"):
            consulta = consulta.where(SolicitudComida.tipoMenu_id== filters["tipo_menu"])
        consulta=aplicar_filtro_condicion(consulta, condicion, es_residente)
        consulta= consulta.group_by(columna_agrupamiento)
        if condicion and condicion.upper() != "TODAS":
            consulta = consulta.having(func.count(distinct(SolicitudComida.solicitud_id)) > 0)

        try:
            consulta_total = select(func.count()).select_from(consulta.subquery())
            total = db.session.execute(consulta_total).scalar_one()
            consulta_paginada = consulta.offset((page - 1) * per_page).limit(per_page)
            filas = db.session.execute(consulta_paginada).all()
        except Exception as exc:
            raise ValueError("Error al obtener el resumen de entregas: "+str(exc))
        total_paginas = ((total + per_page - 1) // per_page if total > 0 else 1)

        return {
            "total": total,
            "pages": total_paginas,
            "current_page": page,
            "resumen": filas,
        }
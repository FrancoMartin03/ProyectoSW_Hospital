from src.core.database import db
from src.core.modelos.pedidos.pedido import Pedido
from src.core.modelos.solicitudes.solicitudComida import SolicitudComida
from src.core.modelos.solicitudes.menu import Menu
from src.core.modelos.autorizaciones.autorizacion import Autorizacion
from src.core.modelos.entregas.entrega import Entrega
from src.core.enums.solicitud_enum import EstadoSolicitud
from datetime import datetime
from sqlalchemy import or_, select, func

def parsear_fecha(valor, nombrecampo):
    if valor is None or str(valor).strip() == '':
        return None
    try:
        return datetime.strptime(
            str(valor).strip(), "%Y-%m-%d"
        ).date()
    except ValueError:
        raise ValueError( f"La '{nombrecampo}' tiene un formato inválido (AAAA-MM-DD).")

def verificar_orden_fechas(fecha_desde, fecha_hasta):
    if fecha_hasta and fecha_desde and fecha_desde > fecha_hasta:
         raise ValueError( "La fecha 'Desde' no puede ser posterior a la fecha 'Hasta'.")

def parsear_estado_solicitud(valor):
    if valor is None or str(valor).strip() == "":
        return None
    valor_str = str(valor).strip()
    try:
        return EstadoSolicitud[valor_str.upper()]
    except KeyError:
       raise ValueError(f"El estado de solicitud '{valor_str}' no es válido.")

class SummaryService:
    @staticmethod
    def get_requests_summary(agrupamiento=None, filters=None):
        """Obtiene un resumen de los pedidos realizados con los filtros """
        if filters is None:
            filters = {}

        fecha_desde = parsear_fecha(filters.get('fecha_desde'), "Fecha 'Desde'")
        fecha_hasta = parsear_fecha(filters.get('fecha_hasta'), "Fecha 'Hasta'")

        verificar_orden_fechas(fecha_desde,fecha_hasta)
        estado_filtro=parsear_estado_solicitud(filters.get("estado"))

        #mapeo los posibles agrupamientos a las columnas que le corresponden
        mapa_agrupamiento = {
            "sector": Pedido.sector_id,
            "tipo_comida": Menu.tipoComida,
            "tipo_menu": SolicitudComida.tipoMenu_id,
            "dia": func.date_trunc('day',Pedido.Fecha),
            "mes": func.date_trunc('month',Pedido.Fecha),
            "semana": func.date_trunc('week',Pedido.Fecha),
        }
        if agrupamiento and agrupamiento not in mapa_agrupamiento:
            raise ValueError(f"El criterio de agrupamiento '{agrupamiento}' no es válido.")
        #si no se agrupo por nada, pongo que se agrupe por sector por defecto
        columna_agrupamiento = mapa_agrupamiento.get(agrupamiento,Pedido.sector_id)
        consulta = (
            select(columna_agrupamiento.label('grupo'), func.count(SolicitudComida.solicitud_id).label('total_solicitudes')) 
            .select_from(Pedido)
            .join(SolicitudComida, Pedido.pedido_id == SolicitudComida.pedido_id)
            .join(Menu, SolicitudComida.menu_id == Menu.menu_id)
        )

        #aplica los filtros que se pasan, si existe se une a la consulta como and
        if fecha_desde:
            consulta = consulta.where(Pedido.Fecha >= fecha_desde)
        if fecha_hasta:
            consulta = consulta.where(Pedido.Fecha <= fecha_hasta)
        if filters.get("sector"):
            consulta = consulta.where(Pedido.sector_id== filters["sector"])
        if filters.get("tipo_comida"):
            consulta = consulta.where(Menu.tipoComida== filters["tipo_comida"])
        if estado_filtro:
            consulta = consulta.where(SolicitudComida.estado==filters["estado"])
        if filters.get("tipo_menu"):
            consulta = consulta.where(SolicitudComida.tipoMenu_id== filters["tipo_menu"])
        consulta= consulta.group_by(columna_agrupamiento)
        return db.session.execute(consulta).all()
        
    @staticmethod
    def get_authorizations_summary(agrupamiento=None, filters=None):
        """Obtiene un resumen de las autorizaciones realizadas, con filtros"""
        if filters is None:
            filters = {}

        mapa_agrupamiento = {
            "sector": Pedido.sector_id,
            "tipo_comida": Menu.tipoComida,
            "tipo_menu": SolicitudComida.tipoMenu_id,
            "dia": func.date_trunc('day', Pedido.Fecha),
            "mes": func.date_trunc('month', Pedido.Fecha),
            "semana": func.date_trunc('week', Pedido.Fecha),
        }
        columna_agrupamiento = mapa_agrupamiento.get(agrupamiento, Pedido.sector_id)

        total_pedidos=func.count(SolicitudComida.solicitud_id).label('total_pedidos')
        total_autorizados=func.count(Autorizacion.autorizacion_id).label('total_autorizados')
        diferencia=(func.count(SolicitudComida.solicitud_id) - func.count(Autorizacion.autorizacion_id)).label('diferencia')
        consulta = (
            select(columna_agrupamiento.label('grupo'), total_pedidos, total_autorizados, diferencia)
            .select_from(SolicitudComida)
            .outerjoin(Autorizacion, SolicitudComida.autorizacion_id == Autorizacion.autorizacion_id) #outerjoin para no ignorar los pedidos sin autorizacion
            .join(Pedido, SolicitudComida.pedido_id == Pedido.pedido_id)
            .join(Menu, SolicitudComida.menu_id == Menu.menu_id)
        )
 
        if filters.get("fecha_desde"):
            consulta = consulta.where(Pedido.Fecha >= filters["fecha_desde"])
        if filters.get("fecha_hasta"):
            consulta = consulta.where(Pedido.Fecha <= filters["fecha_hasta"])
        if filters.get("sector"):
            consulta = consulta.where(Pedido.sector_id== filters["sector"])
        if filters.get("tipo_comida"):
            consulta = consulta.where(Menu.tipoComida== filters["tipo_comida"])
        if filters.get("estado"):
            consulta = consulta.where(SolicitudComida.estado== filters["estado"])
        if filters.get("tipo_menu"):
            consulta = consulta.where(SolicitudComida.tipoMenu_id== filters["tipo_menu"])
        consulta= consulta.group_by(columna_agrupamiento)
        return db.session.execute(consulta).all()
    @staticmethod
    def get_deliveries_summary(agrupamiento=None, filters=None):
        """Obtiene un resumen de las entregas realizadas, con filtros """
        if filters is None:
            filters = {}

        mapa_agrupamiento = {
            "sector": Pedido.sector_id,
            "tipo_comida": Menu.tipoComida,
            "tipo_menu": SolicitudComida.tipoMenu_id,
            "dia": func.date_trunc('day', Autorizacion.fechahora), #por cual fecha se quiere agrupar? Autorizacion o entrega?
            "mes": func.date_trunc('month', Autorizacion.fechahora),
            "semana": func.date_trunc('week', Autorizacion.fechahora),
        }
        columna_agrupamiento = mapa_agrupamiento.get(agrupamiento, Pedido.sector_id)

        total_entregas=func.count(func.distinct(Entrega.entrega_id)).label('total_entregas')
        total_autorizados=func.count(func.distinct(Autorizacion.autorizacion_id)).label('total_autorizados')
        diferencia=(func.count(func.distinct(Autorizacion.autorizacion_id)) - func.count(func.distinct(Entrega.entrega_id))).label('diferencia')

        consulta = (
            select(columna_agrupamiento.label('grupo'),total_autorizados,total_entregas,diferencia)
            .select_from(Autorizacion)
            .outerjoin(Entrega, Autorizacion.autorizacion_id == Entrega.autorizacion_id) 
            .join(SolicitudComida, SolicitudComida.solicitud_id == Autorizacion.solicitud_id)
            .join(Pedido, SolicitudComida.pedido_id == Pedido.pedido_id)
            .join(Menu, SolicitudComida.menu_id == Menu.menu_id)
            #.where(Autorizacion.resultado == True) --> puedo poner este filtro, pq rechazadas no tienen entrega 
        ) #ver relacion de solicitud con autorizacion

        if filters.get("fecha_desde"):
            consulta = consulta.where(Autorizacion.fechahora >= filters["fecha_desde"])
        if filters.get("fecha_hasta"):
            consulta = consulta.where(Autorizacion.fechahora <= filters["fecha_hasta"])
        if filters.get("sector"):
            consulta = consulta.where(Pedido.sector_id== filters["sector"])
        if filters.get("tipo_comida"):
            consulta = consulta.where(Menu.tipoComida== filters["tipo_comida"])
        if filters.get("estado") is not None and filters["estado"] != "": #aca es necesario filtrar por estado? si ya se autorizaron
            estado_bool= str(filters["estado"]).lower() in ("true","1")
            consulta = consulta.where(SolicitudComida.estado== estado_bool)
        if filters.get("tipo_menu"):
            consulta = consulta.where(SolicitudComida.tipoMenu_id== filters["tipo_menu"])

        consulta= consulta.group_by(columna_agrupamiento)
        return db.session.execute(consulta).all()

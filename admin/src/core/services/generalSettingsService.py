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
from src.core.modelos.personas.tipoPersona import TipoPersona
from src.core.modelos.configuracion.configuration import SystemConfiguration
from src.core.validators.configurationValidator import validar_horario_corte, validar_parametros_generales
from src.core.excepciones.excepciones import ValidationError

class generalSettingsService:

    @staticmethod
    def get_paginated_menu_types(page=1, per_page=25):
        page = max(page or 1, 1)
        per_page = min(max(per_page or 25, 1), 25)

        #si no existen tipos de menú, se devuelve un error
        try:
            tipos_menu = db.session.scalars(
                select(TipoMenu)
                .order_by(TipoMenu.tipo) #ordenar por tipo de forma alfabética
                .offset((page - 1) * per_page) #el parametro recibido es 1, por lo que se resta 1 y se multiplica por la cantidad de elementos por página, para obtener el offset correcto
                .limit(per_page) #limitamos por página la cantidad recibida
            )
        except Exception as exc:
             #se capta en el controlador y se devuelve un error 400
            raise ValueError ("Error al obtener los tipos de menú: " + str(exc))

        #ahora que tenemos todos los tipos de menu, necesitamos obtener la cantidad total de tipos de menú para poder calcular la paginación
        try:
            total_tipos_menu = db.session.scalar(
                select(func.count(TipoMenu.tipo_menu_id))
            )
        except Exception as exc:
            raise ValueError("Error al obtener la cantidad total de tipos de menú: " + str(exc))

        #ahora que tenemos la cantidad total de tipos de menú, podemos calcular la cantidad de páginas
        total_paginas = (total_tipos_menu + per_page - 1) // per_page  # redondeo hacia arriba

        #ahora que tenemos la cantidad total de páginas, podemos devolver el resultado
        return {
            "menu_types": [tipo_menu for tipo_menu in tipos_menu],
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total_items": total_tipos_menu,
                "total_pages": total_paginas,
            },
        }

    @staticmethod
    def update_horario_corte(valor):
        """Actualiza el horario de corte en la configuración del sistema."""
        datos, errores = validar_horario_corte(valor)
        if errores:
            raise ValidationError("Horario de corte inválido", campos=errores)

        try:
            #obtiene la configuración y actualiza el horario.
            config = generalSettingsService.get_system_configuration()
            config.horario_corte = datos["horario_corte"]
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

        return config

    @staticmethod
    def update_parametros_generales(form):
        """Guarda juntos el horario de corte, los registros por página y los horarios de comidas."""
        datos_corte, errores = validar_horario_corte(form.get("horario_corte"))
        datos, errores_parametros = validar_parametros_generales(form)
        errores.update(errores_parametros)
        if errores:
            raise ValidationError("Configuración inválida", campos=errores)

        try:
            config = generalSettingsService.get_system_configuration()
            for campo, valor in {**datos_corte, **datos}.items():
                setattr(config, campo, valor)
            db.session.commit()
        except Exception:
            db.session.rollback()
            raise

        return config

    @staticmethod
    def get_paginated_personnel_types(page=1, per_page=25):
        page = max(page or 1, 1) #esto asegura que la página sea al menos 1
        per_page = min(max(per_page or 25, 1), 25) #esto asegura que la cantidad de elementos por página sea al menos 1 y como máximo 25

        #si no exiten tipos de personal, devolvemos error
        try:
            tipos_personal = db.session.scalars(
                select(TipoPersona)
                .order_by(TipoPersona.TipoPersona)
                .offset((page - 1) * per_page)
                .limit(per_page)
            ).all()
        except Exception as e:
            raise ValueError("Error al obtener los tipos de personal: " + str(e)) # e es la excepción capturada, se convierte a string para poder concatenarlo con el mensaje de error

        #Sabemos que pasado el try, existe al menos un tipo de personal, 
        # entonces calculamos la cant total para las páginas
        total_tipos_personal = db.session.scalar(
            select(func.count(TipoPersona.tipo_persona_id))
        ) or 0
        total_paginas = (total_tipos_personal + per_page - 1) // per_page  # la cuenta es: totalTiposPersonal + perPage (que es 25) - 1 (porque 25-1 = 24) // perPage (que es 25) = totalPaginas. Esto redondea hacia arriba, porque si hay 26 tipos de personal, se necesitan 2 páginas.

        return {
            "personnel_types": tipos_personal,
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total_items": total_tipos_personal,
                "total_pages": total_paginas,
            },
        }

    @staticmethod
    def get_system_configuration():
        """Obtiene la configuración global del sistema, creándola si no existe."""
        config = db.session.scalar(select(SystemConfiguration).limit(1))
        if not config:
            config = SystemConfiguration(
                maintenance_mode=False,
                maintenance_message="El sistema se encuentra en mantenimiento programado."
            )
            db.session.add(config)
            db.session.commit()
        return config

    @staticmethod
    def update_system_configuration(maintenance_mode: bool, maintenance_message: str):
        """Actualiza el estado y el mensaje del modo mantenimiento."""
        config = generalSettingsService.get_system_configuration()
        
        try:
            config.maintenance_mode = maintenance_mode
            config.maintenance_message = maintenance_message.strip()
            db.session.commit()
            return config
        except Exception as exc:
            db.session.rollback()
            raise ValueError("Error al actualizar la configuración de mantenimiento: " + str(exc))

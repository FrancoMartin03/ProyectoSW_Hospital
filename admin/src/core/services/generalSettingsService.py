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

class generalSettingsService:

    @staticmethod
    def get_paginated_menu_types(page=1, per_page=25):
        page = max(page or 1, 1)
        per_page = min(max(per_page or 25, 1), 100)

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
        
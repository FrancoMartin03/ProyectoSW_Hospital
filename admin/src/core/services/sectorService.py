from src.core.database import db
from src.core.modelos.sectores.sector import Sector
from src.core.modelos.personas.persona import Persona
from src.core.modelos.historiales.historialSector import HistorialSector
from sqlalchemy.orm import joinedload
from sqlalchemy import or_, select, func
from datetime import date,datetime,time
import math
from src.core.DTOs.sector_dto import SectorEntregaDTO
from src.core.DTOs.persona_dto import PersonaDTO

def parsear_fecha(valor, nombrecampo): #despues poner en otro archivo e importar
    if valor is None or str(valor).strip() == '':
        return None
    try:
        return datetime.strptime(
            str(valor).strip(), "%Y-%m-%d"
        ).date()
    except ValueError:
        raise ValueError( f"La '{nombrecampo}' tiene un formato inválido (AAAA-MM-DD).")

class SectorService:
    @staticmethod
    def get_sectors(page=1, per_page=25 ,filters=None): #lo de la pagina capaz lo saco porque son pocos sectores
        """obtiene los sectores con el filtro de activo o inactivo"""
        if filters is None:
            filters ={}

        page = max(page or 1,1)
        per_page= min(max(per_page or 25,1), 25)
        
        consulta =(select(Sector))
        if filters.get("estado") is not None:
            consulta =consulta.where(Sector.activo== filters["estado"])

        try:
            consulta_total = select(func.count()).select_from(consulta.subquery())
            total = db.session.execute(consulta_total).scalar_one()
        except Exception as exc:
            raise ValueError("Error al obtener el total de sectores: "+ str(exc))
        
        try:
            consulta_paginada = consulta.offset((page - 1) * per_page).limit(per_page)
            sectores_db = db.session.execute(consulta_paginada).scalars().all()
        except Exception as exc:
            raise ValueError("Error al obtener los sectores: " + str(exc))

        sectores_dto = [
            SectorEntregaDTO.from_entity(sector)
            for sector in sectores_db
        ]
        total_pages= math.ceil(total/per_page) if per_page > 0 else 1
        return {
            "total": total,
            "pages": total_pages,
            "current_page": page,
            "sectores": sectores_dto
        }
    @staticmethod
    def get_sector_by_id(sector_id):
        """obtiene un sector por su id"""
        try:
            sector=db.session.get(Sector, sector_id)
        except Exception as exc:
            raise ValueError("Error al obtener el sector: "+ str(exc))
        return SectorEntregaDTO.from_entity(sector) if sector else None
    @staticmethod
    def get_sector_personnel(page=1, per_page=25, filters=None):
        page=max(page or 1, 1)
        per_page= min(max(per_page or 25, 1), 25)
        #parsear_fecha, lo parsea y luego valida el formato
        fecha_val=parsear_fecha(filters.get("fecha"), "Fecha")
        if fecha_val> date.today():
            raise ValueError("La fecha ingresada aún no sucedió")
        consulta=(
            select(Persona)
            .distinct()
            .options(joinedload(Persona.tipo))
            .join(HistorialSector, Persona.dni == HistorialSector.persona_dni)
            .where(
                HistorialSector.sector_id==filters["sector"],
                Persona.activo == True,
                func.date(HistorialSector.fecha_desde) <= fecha_val,
                or_(HistorialSector.fecha_hasta.is_(None),
                    func.date(HistorialSector.fecha_hasta) >= fecha_val
                )
            )
        )
        try:
            consulta_total = select(func.count()).select_from(consulta.subquery()) #total para paginacion
            total = db.session.execute(consulta_total).scalar_one()
        except Exception as exc:
            raise ValueError("Error al obtener el total del personal del sector: "+ str(exc))

        #paginacion  
        try: 
            consulta_paginada = consulta.offset((page - 1) * per_page).limit(per_page)
            personas_db = db.session.execute(consulta_paginada).scalars().all()
        except Exception as exc:
            raise ValueError("Error al obtener el personal del sector: "+ str(exc))
        
        personas_dto=[
            PersonaDTO.from_entity(persona)
            for persona in personas_db
        ]
        total_pages = math.ceil(total / per_page) if per_page > 0 else 1

        return {
            "total": total,
            "pages": total_pages,
            "current_page": page,
            "personas": personas_dto
        }
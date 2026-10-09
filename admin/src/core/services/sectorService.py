from src.core.database import db
from src.core.modelos.sectores.sector import Sector
from src.core.modelos.personas.persona import Persona
from sqlalchemy import or_, select, func
from datetime import date,datetime,time
import math
from src.core.DTOs.sector_dto import SectorEntregaDTO

class SectorService:
    @staticmethod
    def get_sectors(page=1, per_page=25 ,filters=None): #lo de la pagina capaz lo saco porque son pocos sectores
        """obtiene los sectores con el filtro de activo o inactivo"""
        if filters is None:
            filters ={}

        if page < 1 or per_page < 1:
            raise ValueError("La pagina y el tamaño de página deben ser mayores que cero")
        
        consulta =(select(Sector))
        if filters.get("estado") is not None:
            consulta =consulta.where(Sector.activo== filters["estado"])
        consulta_total = select(func.count()).select_from(consulta.subquery())
        total = db.session.execute(consulta_total).scalar_one()
        
        consulta_paginada = consulta.offset((page - 1) * per_page).limit(per_page)
        sectores_db = db.session.execute(consulta_paginada).scalars().all()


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
        sector=db.session.get(Sector, sector_id)
        return SectorEntregaDTO.from_entity(sector) if sector else None
    @staticmethod
    def get_sector_personnel(page=1, per_page=25, filters=None):
        if page < 1 or per_page < 1:
            raise ValueError("La pagina y el tamaño de página deben ser mayores que cero")
        consulta=(
            select(Persona)
            .where(
                Persona.sector_id==filters["sector"],
                Persona.activo == True
            )
        )
        fecha_val=filters.get("fecha")
        if fecha_val is not None:
            try:
                fecha_obj = datetime.strptime(fecha_val.strip(), "%Y-%m-%d").date()
            except ValueError:
                raise ValueError("El formato de la fecha no es válido. Debe ser AAAA-MM-DD")
        else:
            fecha_val=date.today()
            
        if filters.get("fecha")> date.today():
            raise ValueError("La fecha ingresada aún no sucedió")
        #logica para consultar fecha () --> consultar a los chicos si agregar un atributo tipo: fecha de baja
        
        consulta_total = select(func.count()).select_from(consulta.subquery()) #total para paginacion
        total = db.session.execute(consulta_total).scalar_one()

        #paginacion    
        consulta_paginada = consulta.offset((page - 1) * per_page).limit(per_page)
        personas_db = db.session.execute(consulta_paginada).scalars().all()

        #personal_dto=
        total_pages = math.ceil(total / per_page) if per_page > 0 else 1

        #return
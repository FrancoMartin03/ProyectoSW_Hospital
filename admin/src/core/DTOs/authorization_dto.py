# Vamos a definir un Objeto python (DTO) que sirve para devolver la información que se quiera mostrar en el front.
# En este caso vamos a devolver un objeto que contenga el pedido actualizado con las personas y comidas autorizadas, junto con los totales resultantes.

class AutorizacionDTO:
    resultado: str
    fechahora: str
    nombre_usuario: str
    pedido_id: int
    estado_pedido: str
    total_solicitudes: int
    total_autorizadas: int
    solicitudes_autorizadas: list["SolicitudDetalladaDTO"]  # Lista de solicitudes con sus detalles

class SolicitudDetalladaDTO:
    solicitud_id: int
    persona_dni: str
    persona_nombre: str
    menu_nombre: str
    tipo_menu_nombre: str
    condicion: str
    autorizada: bool


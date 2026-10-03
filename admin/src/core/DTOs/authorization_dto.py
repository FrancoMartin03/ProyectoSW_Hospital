# Vamos a definir un Objeto python (DTO) que sirve para devolver la información que se quiera mostrar en el front.
# En este caso vamos a devolver un objeto que contenga el pedido actualizado con las personas y comidas autorizadas, junto con los totales resultantes.

class AutorizacionDTO:
    resultado: str
    fechahora: str
    nombre_usuario: str
    pedido_id: int
  
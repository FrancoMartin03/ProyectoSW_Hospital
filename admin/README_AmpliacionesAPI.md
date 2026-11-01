# Ampliaciones de la API de entregas

Este documento describe los cambios del backend relacionados con los cambios especificados para la entrega 2, de la sección "Ampliaciones de la API".

A continuación, cada uno de los módulos con sus cambios

## Entregas

_POST /api/deliveries_

Cambios en la forma de registrar entregas. Antes se podía agregar de manera libre solicitudes a entregar y cuando se pulsaba registrar entregas, se avisaba si alguna
solicitud poseía algún error o si la solicitud estaba duplicada.
Ahora algunos errores se muestran en el botón "_Agregar_":
  - Al pulsar "_Agregar_": ahora se valida si la comida autorizada está o no autotizada para el día de hoy, si ya fue entregada, sumado a las validaciones del formato de DNI.

  - Al pulsar "_Registrar Entregas_": Se valida comida ya entregada(esto se valida también acá por si alguien retira la comida en otro lado antes, así por más que se agregue en el listado siempre se verifica que no haya sido entregada); si está repetida en el listado de comidas a entregar, si se asignó el responsable, si el responsable es un tercero si se ingresaron todos los datos obligatorios

Para registrar una entrega se hicieron cambios para ajustar a lo especificado en el documento "Entrega 2":

- El tipo de menú no se recibe como dato del cliente: el sistema lo toma de la solicitud autorizada correspondiente,
- Si se incluye una sola persona, esa persona queda asignada automáticamente como responsable y no hace falta enviar `responsable`.
- Si se incluyen al menos 2 personas distintas, `responsable` es obligatorio. Para seleccionar una de ellas, se envía, por ejemplo, `{"person_id": "22444555"}` (seleccionable desde el selector, no se ingresa manualmente). Para un tercero no registrado se envían `dni`, `nombre` y `apellido`.
- Un responsable tercero debe no existir en el listado de personas. Al elegir una persona incluida en la entrega actual, se guarda su DNI como responsable y no se guardan datos de tercero.


El modelo `Entrega`(entrega.py) ahora guarda:

- `responsable_dni`, obligatorio y sin clave foránea a `persona.dni`, dado que puede pertenecer a un tercero no registrado.
- `responsable_nombre` y `responsable_apellido`, opcionales, según el responsable que se seleccione (tercero o no).

El detalle de entrega muestra el nombre del tercero cuando se guardó esa información, o el nombre del personal cuando el DNI corresponde a alguien del personal que formaba parte de la entrega. El DTO de registro representa por separado a las personas incluidas y al responsable.
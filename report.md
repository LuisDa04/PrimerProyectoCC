# Informe del Proyecto: Gestor de Eventos Hospitalarios

## 1. Introducción

El presente informe documenta el desarrollo del proyecto "Gestor de
Eventos Hospitalarios", una aplicación de escritorio desarrollada en
Python que permite administrar y organizar eventos médicos en un
hospital a través de un calendario interactivo. El sistema gestiona
consultas, cirugías, emergencias, chequeos, terapias y exámenes
médicos, verificando automáticamente la disponibilidad de recursos
por intervalo de tiempo y respetando un conjunto de restricciones
propias del dominio hospitalario, como co-requisitos entre recursos
y exclusiones mutuas.

El proyecto fue desarrollado como parte de la asignatura de
Programación, con el objetivo de aplicar los conceptos fundamentales
de la programación estructurada, el manejo de estructuras de datos,
la persistencia de información y el diseño de interfaces de usuario.
A lo largo del desarrollo se enfrentaron diversos desafíos técnicos
que permitieron consolidar habilidades en el manejo del lenguaje
Python y sus bibliotecas estándar.

## 2. Descripción del Programa

El Gestor de Eventos Hospitalarios es una aplicación con interfaz
gráfica construida con Tkinter que permite a un usuario planificar
eventos médicos asignando recursos humanos y materiales, dentro de
un horario hospitalario definido. La aplicación garantiza que no
existan conflictos en la asignación de recursos y que se respeten
las reglas de negocio del dominio hospitalario.

Las funcionalidades principales del programa son las siguientes:

- Visualización de un calendario mensual interactivo con navegación
  entre meses y años, donde los días con eventos se resaltan en
  color azul (#1e3a5f) y al pasar el cursor sobre ellos se muestra
  un resumen con los eventos programados.
- Creación de eventos médicos con selección de tipo de evento,
  intervalo de tiempo, doctor, enfermeras y recursos. La interfaz
  se adapta dinámicamente según el tipo de evento seleccionado,
  mostrando u ocultando campos según sea necesario.
- Validación automática de restricciones del dominio antes de
  guardar un evento, incluyendo reglas de co-requisito como que
  un quirófano requiere dos enfermeras, o que el equipo de rayos X
  solo puede ser operado por el radiólogo certificado.
- Búsqueda automática de horarios disponibles mediante el algoritmo
  "Buscar Hueco", que encuentra el primer hueco entre eventos
  existentes donde todos los recursos necesarios estén libres,
  comenzando desde las 08:00.
- Visualización informativa de eventos al presionar "Día Siguiente"
  sobre un día con eventos, mostrando los detalles sin opción de
  borrado.
- Visualización de estadísticas generales, incluyendo total de
  eventos, distribución por tipo y doctores más ocupados.
- Consulta de la agenda completa de cualquier recurso, ya sea un
  doctor, una enfermera o un recurso material, mostrando todos sus
  eventos ordenados por fecha y hora.
- Exportación e importación del estado completo de la base de datos
  en formato JSON, permitiendo respaldar y restaurar la información
  o cambiar entre distintos escenarios de configuración.
- Reseteo completo de la base de datos desde el menú Archivo,
  eliminando todos los eventos y limpiando el estado visual del
  calendario.
- Persistencia de datos mediante SQLite, con migración automática
  del esquema para incorporar nuevas funcionalidades sin perder
  los datos existentes.

El programa está diseñado para ejecutarse en los sistemas operativos
Windows, macOS y Linux, siempre que dispongan de Python 3.8 o
superior con Tkinter instalado.

## 3. Decisiones de Diseño

### 3.1 Lenguaje de Programación y Bibliotecas

Se eligió Python como lenguaje de programación por su claridad
sintáctica, su amplia biblioteca estándar y su facilidad para crear
prototipos funcionales en poco tiempo. La decisión de utilizar
exclusivamente la biblioteca estándar de Python, sin recurrir a
dependencias externas, fue intencionada: esto garantiza que el
programa pueda ejecutarse en cualquier entorno con una instalación
básica de Python, sin necesidad de instalar paquetes adicionales
mediante pip.

Tkinter fue seleccionado como framework de interfaz gráfica por ser
el único incluido en la biblioteca estándar de Python para este
propósito. Si bien existen alternativas más modernas como PyQt o
Kivy, Tkinter ofrece la ventaja de no requerir instalación adicional
y ser suficiente para las necesidades del proyecto.

SQLite se eligió como motor de base de datos por su naturaleza
embebida: no requiere un servidor separado, los datos se almacenan
en un único archivo y la biblioteca sqlite3 viene incluida en la
instalación estándar de Python. Esto simplifica enormemente la
distribución del programa.

### 3.2 Estructura del Código

El código se organizó en módulos independientes siguiendo el
principio de separación de responsabilidades. Cada módulo tiene
una función claramente definida:

- main.py actúa como orquestador, inicializando la ventana
  principal, la base de datos y el calendario, y coordinando la
  comunicación entre los distintos componentes.
- calendario.py se encarga exclusivamente de la representación
  visual del calendario mensual y la interacción del usuario con
  este.
- database.py encapsula todas las operaciones de base de datos,
  incluyendo las consultas de disponibilidad con resolución de
  conflictos por intervalo de tiempo.
- constraints.py define y evalúa las reglas de negocio del dominio
  hospitalario, separando la lógica de validación del resto de la
  aplicación.
- json_handler.py gestiona la exportación e importación de datos
  en formato JSON.
- resource_view.py proporciona una interfaz para consultar la
  agenda de un recurso específico.
- utils.py contiene funciones auxiliares reutilizables.

Esta organización facilita el mantenimiento del código, permite
probar cada módulo de forma independiente y hace que sea sencillo
extender la funcionalidad en el futuro.

### 3.3 Manejo de Intervalos de Tiempo

Una de las decisiones de diseño más importantes fue cómo representar
y manipular los intervalos de tiempo. Se optó por almacenar las horas
como cadenas en formato HH:MM y convertirlas a minutos desde la
medianoche para las comparaciones. La función horarios_se_superponen
implementa la lógica de detección de conflictos utilizando la
fórmula clásica de superposición de intervalos: dos intervalos se
superponen si el inicio de uno es menor que el fin del otro y
viceversa.

Se definió una granularidad de treinta minutos para los intervalos,
con un horario hospitalario de 08:00 a 20:00. Esto proporciona un
equilibrio adecuado entre flexibilidad y simplicidad.

### 3.4 Motor de Restricciones

El motor de restricciones se diseñó como un conjunto de reglas
declarativas evaluadas por una función central. Cada regla incluye
un identificador único, una descripción legible, una función de
aplicación que determina si la regla es relevante para el evento,
una función de validación que comprueba si se cumple, y un mensaje
de error descriptivo. Este diseño permite añadir nuevas reglas sin
modificar la lógica de validación existente.

Las reglas se dividen en dos categorías: co-requisitos, que exigen
que ciertos recursos estén presentes juntos, y exclusiones mutuas,
que prohíben que ciertos recursos aparezcan juntos en el mismo
evento.

### 3.5 Interfaz de Usuario

La interfaz de usuario se diseñó pensando en la usabilidad. El
calendario ocupa la mayor parte de la pantalla y proporciona
retroalimentación visual inmediata: los días con eventos se
muestran en azul (#1e3a5f) con texto blanco, el día de inicio
y los días visitados se marcan en púrpura (#9C27B0), y los
tooltips ofrecen información detallada al pasar el cursor.

La interacción con el calendario se realiza mediante doble clic
para crear eventos y clic derecho para establecer el día de
inicio (restringido a hoy o futuro). El botón "Día Siguiente"
permite avanzar día por día, coloreando en púrpura tanto el día
actual como el siguiente, y mostrando los eventos del día si
existen mediante una ventana informativa.

La ventana de creación de eventos se adapta dinámicamente según
el tipo de evento seleccionado, mostrando los campos necesarios
y filtrando los recursos disponibles según el horario escogido.
El botón "Buscar Hueco" proporciona una asistencia inteligente
que sugiere automáticamente el primer horario disponible
analizando los intervalos entre eventos existentes.

## 4. Algoritmo de Búsqueda de Huecos

Uno de los componentes más interesantes del proyecto es el
algoritmo de búsqueda automática de horarios, implementado en el
método buscar_hueco_disponible de la clase DatabaseManager. Este
algoritmo resuelve un problema clásico de planificación: encontrar
el primer intervalo de tiempo donde todos los recursos necesarios
estén disponibles.

A diferencia de un enfoque de exploración por franjas fijas, el
algoritmo implementado se basa en encontrar **huecos entre eventos
existentes**, analizando los intervalos reales del día. Funciona
de la siguiente manera:

1. Recibe como entrada la lista de recursos obligatorios, la
   cantidad de enfermeras requeridas, la duración del evento en
   minutos y el intervalo horario a considerar.
2. Comienza desde las 08:00 del día indicado y obtiene todos los
   eventos del día que ocupan alguno de los recursos solicitados,
   ordenados por hora de inicio.
3. Itera sobre los eventos del día examinando el espacio entre el
   fin de un evento y el inicio del siguiente. Para cada intervalo
   libre, verifica que tenga la duración mínima requerida.
4. Para cada intervalo candidato, consulta qué recursos están
   ocupados en ese momento mediante el método auxiliar
   _buscar_en_intervalo, que evalúa superposición de horarios y
   disponibilidad de enfermeras.
5. Si encuentra un intervalo que cumple todas las condiciones
   (todos los recursos libres y suficientes enfermeras), lo
   devuelve inmediatamente como resultado.
6. Si no encuentra hueco en el día actual, avanza al día siguiente
   y repite el proceso, hasta un máximo de sesenta días.
7. Si agota todos los días sin encontrar un intervalo, devuelve
   None.

Este algoritmo tiene la ventaja de no explorar franjas fijas de
treinta minutos, sino que analiza los espacios reales entre
eventos, lo que permite encontrar huecos de cualquier tamaño
dentro del horario hospitalario. Para el caso peor de sesenta
días con una base de datos con cientos de eventos, el algoritmo
se ejecuta en tiempo aceptable para una aplicación interactiva.

## 5. Restricciones del Dominio

El dominio hospitalario elegido para el proyecto presenta una rica
variedad de reglas de negocio que permiten demostrar las capacidad
del sistema para manejar restricciones complejas. Se implementaron
un total de ocho reglas distribuidas en dos categorías.

### Co-requisitos (Inclusión)

Las reglas de co-requisito establecen que ciertos recursos exigen
la presencia de otros recursos complementarios en el mismo evento.
Se implementaron las siguientes reglas:

- Los quirófanos requieren al menos dos enfermeras asignadas, ya
  que una cirugía necesita personal de apoyo suficiente.
- El equipo de rayos X solo puede ser operado por el doctor Carlos
  Rodríguez, que es el radiólogo certificado del hospital.
- El equipo de ultrasonido solo puede ser utilizado por la doctora
  María López, especialista en imágenes médicas.
- La ambulancia requiere dos enfermeras, una para atender al
  paciente y otra para manejar el equipo médico durante el traslado.
- Todo consultorio requiere al menos una enfermera para asistir al
  doctor durante la consulta.

### Exclusiones Mutuas

Las reglas de exclusión mutua prohíben que ciertos recursos
aparezcan juntos en el mismo evento:

- Un quirófano y un consultorio no pueden asignarse simultáneamente
  porque representan espacios físicos diferentes y mutuamente
  excluyentes.
- Los equipos de rayos X y ultrasonido no pueden usarse juntos por
  protocolos de seguridad del hospital.
- La ambulancia no puede estar asignada al mismo tiempo que el
  equipo de rayos X, ya que la ambulancia debe permanecer
  disponible para emergencias externas.

Estas restricciones se validan automáticamente antes de guardar
cada evento y, si alguna se viola, el sistema muestra un mensaje
de error claro que explica la regla incumplida.

## 6. Dificultades Encontradas y Soluciones

Durante el desarrollo del proyecto surgieron diversas dificultades
que requirieron análisis y soluciones creativas.

### 6.1 Migración de la Base de Datos

Una de las primeras dificultades fue añadir las columnas de tiempo
a la base de datos existente sin perder los datos almacenados.
La solución fue implementar un mecanismo de migración que verifica
la existencia de las columnas mediante PRAGMA table_info y las
añade con ALTER TABLE si es necesario. Esto permite que el programa
funcione tanto con bases de datos nuevas como con bases creadas
por versiones anteriores.

### 6.2 Detección de Conflictos por Intervalo

Originalmente, el sistema solo verificaba la disponibilidad de
recursos por día completo. Migrar a un sistema de verificación por
intervalo de tiempo requirió rediseñar las consultas SQL y añadir
la lógica de superposición de intervalos. La solución fue crear
una función independiente para la detección de superposición y
modificar el método obtener_recursos_disponibles para aceptar
parámetros de hora y realizar el filtrado temporal directamente
en la aplicación.

### 6.3 Integración de Restricciones en la Interfaz

Incorporar la validación de restricciones en el flujo de creación
de eventos requirió coordinar la interfaz de usuario con el motor
de validación. La solución fue validar las restricciones en el
momento de guardar, justo después de la validación de campos
obligatorios pero antes de escribir en la base de datos. Esto
permite que el usuario complete todos los campos primero y luego
reciba retroalimentación sobre las reglas de negocio.

### 6.4 Diseño del Algoritmo de Búsqueda de Huecos

El diseño del algoritmo de búsqueda de huecos presentó el desafío
de equilibrar la exhaustividad con la eficiencia. La solución fue
limitar la búsqueda a sesenta días en el futuro y analizar los
huecos entre eventos existentes en lugar de explorar franjas fijas,
lo que proporciona un equilibrio adecuado entre encontrar un hueco
y no consumir demasiados recursos de cómputo.

### 6.5 Rediseño del Sistema de Interacción y Color

Originalmente, la interacción con el calendario permitía pintar
días con clic izquierdo y el día seleccionado se mostraba en azul
oscuro. Este enfoque fue rediseñado para separar claramente la
selección interna de la visualización. Se introdujo el clic derecho
como único mecanismo para marcar visualmente el día de inicio
(color púrpura), y el botón "Día Siguiente" pasó a pintar los
días visitados del mismo color púrpura. Los días con eventos
cambiaron de verde a azul para mantener una jerarquía visual clara:
púrpura (estado activo) prevalece sobre azul (tiene eventos), que
a su vez prevalece sobre blanco (vacío). Además, se creó un
rastreador independiente (dia_sgte_pos) para que la posición de
"Día Siguiente" no se vea afectada por el doble clic en otros días.

### 6.6 Ventana de Eventos Puramente Informativa

La ventana de visualización de eventos del día pasó de ser una
herramienta de eliminación con checkboxes y confirmación a una
ventana exclusivamente informativa con un solo botón "Continuar".
Esto simplificó el flujo de usuario y eliminó la necesidad de
callbacks de eliminación y actualización de la vista. El uso de
wait_window garantiza que la ejecución se pause hasta que el
usuario cierre la ventana, manteniendo un flujo modal predecible.

### 6.7 Reseteo Completo de la Base de Datos

Se añadió una opción de reseteo en el menú Archivo que elimina
todos los eventos de la base de datos y limpia el estado visual
del calendario (día seleccionado, día de inicio, días visitados).
El principal desafío fue asegurar que todos los estados visuales
se limpiaran antes de recargar el calendario, para evitar
referencias huérfanas a días que ya no existen.

## 7. Guía de Uso

Para ejecutar el programa, simplemente abra una terminal en el
directorio del proyecto y ejecute:

python main.py

Al iniciar, se mostrará el calendario del mes actual. Los días
con eventos aparecen en azul. Para crear un evento, haga doble
clic en el día deseado. Seleccione el tipo de evento, el horario
y los recursos necesarios. Si no sabe qué horario elegir, presione
el botón "Buscar Hueco" para obtener una sugerencia automática.
Una vez completados todos los campos, presione "Guardar". El
sistema validará automáticamente las restricciones y, si todo es
correcto, guardará el evento.

Para marcar un día como punto de partida, haga clic derecho sobre
él (solo se permite desde hoy en adelante). El día se coloreará
en púrpura.

Para avanzar día por día, use el botón "Día Siguiente". Este
coloreará el día actual y el siguiente en púrpura. Si el día
siguiente tiene eventos, se abrirá una ventana informativa
mostrando los detalles; presione "Continuar" para cerrarla y
seguir avanzando.

Para consultar la agenda de un recurso, use el menú "Ver" y
seleccione "Agenda del Recurso". Elija el tipo de recurso y su
nombre para ver todos los eventos asociados.

Para exportar o importar datos, use las opciones del menú
"Archivo". Para eliminar todos los eventos y empezar de cero,
seleccione "Resetear Base de Datos" en el mismo menú.

## 8. Conclusiones

El desarrollo de este proyecto permitió aplicar y consolidar
conceptos fundamentales de programación, incluyendo el manejo
de estructuras de datos, la persistencia de información, el
diseño de interfaces de usuario y la implementación de algoritmos
de búsqueda. La organización modular del código facilita su
mantenimiento y extensión futura.

La elección de Python como lenguaje de programación, combinada
con la biblioteca estándar, demostró ser adecuada para este tipo
de aplicación, permitiendo desarrollar una solución funcional sin
dependencias externas. Tkinter, aunque limitado en comparación
con frameworks más modernos, resultó suficiente para implementar
una interfaz de usuario funcional y atractiva.

El motor de restricciones y el algoritmo de búsqueda de huecos
representan los componentes más sofisticados del proyecto, y su
implementación exitosa demuestra la capacidad del sistema para
resolver problemas reales de planificación y asignación de
recursos.

## 9. Referencias

- Documentación oficial de Python: https://docs.python.org/3/
- Documentación de Tkinter: https://docs.python.org/3/library/tkinter.html
- Documentación de SQLite: https://docs.python.org/3/library/sqlite3.html
- Guía de entrega del proyecto: https://github.com/matcom/programming

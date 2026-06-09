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
  usando la duración mínima según el tipo de evento (30 min para
  consultas, 120 min para cirugías, etc.).
- Persistencia del estado visual del calendario (día de inicio,
  días visitados) en la base de datos, sobrevive al cierre de la
  aplicación y se restaura al abrir.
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

Al usar Python como lenguaje de programación se aprovehó su claridad
sintáctica, su amplia biblioteca estándar y su facilidad para crear
prototipos funcionales en poco tiempo. La decisión de utilizar
exclusivamente la biblioteca estándar de Python, sin recurrir a
dependencias externas, fue intencionada: esto garantiza que el
programa pueda ejecutarse en cualquier entorno con una instalación
básica, sin necesidad de instalar paquetes adicionales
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
- window.py implementa la ventana modal de creación y edición de
  eventos (VentanaDetalle), que adapta dinámicamente los campos
  según el tipo de evento, filtra recursos disponibles por horario
  y valida las restricciones del dominio antes de guardar.
- window2.py contiene dos ventanas secundarias: VentanaInfoEventos
  (lista informativa de eventos al usar "Día Siguiente") y
  VentanaEventosPendientes (días no visitados con eventos
  pendientes de revisión).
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
muestran en azul (#1e3a5f) con texto blanco, los días visitados
se marcan en morado claro (#CE93D8), y los tooltips ofrecen
información detallada al pasar el cursor. La posición actual
(día en el que se está trabajando) se indica con un borde
verde (#00b894), que se superpone al color de fondo del día.

La interacción con el calendario se realiza mediante doble clic
para crear eventos y clic derecho para establecer el día de
inicio. El día de inicio solo se puede marcar una vez; una vez
fijado no se puede cambiar, ni siquiera después de comenzar la
navegación. Al marcarlo, se convierte automáticamente en la
posición actual y se le asigna el borde verde. El botón "Día
Siguiente" permite avanzar día por día: el día actual se
colorea en morado claro como visitado, el borde verde se
traslada al día siguiente, y si el día actual tiene eventos
se muestra una ventana informativa.

La ventana de creación de eventos se adapta dinámicamente según
el tipo de evento seleccionado, mostrando los campos necesarios
y filtrando los recursos disponibles según el horario y el tipo
de evento escogido. Inicialmente el combo de recursos aparece
vacío hasta que se selecciona un tipo de evento.
El botón "Buscar Hueco" proporciona una asistencia inteligente
que sugiere automáticamente el primer horario disponible
analizando los intervalos entre eventos existentes, con una
duración adaptada al tipo de evento seleccionado (por ejemplo,
120 minutos para una cirugía programada).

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
   minutos (derivada automáticamente del tipo de evento) y el
   intervalo horario a considerar.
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

## 6. Guía de Uso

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
él. El día de inicio solo se puede marcar una vez; una vez fijado
no se puede cambiar. El día se marcará con un borde verde
indicando que es la posición actual. Si el día tiene eventos, el
fondo azul se conserva y el borde verde se superpone.

Para avanzar día por día, use el botón "Día Siguiente". El día
actual se coloreará en morado claro como visitado y el borde
verde se moverá al día siguiente. Si el día actual tiene eventos,
se abrirá una ventana informativa mostrando los detalles;
presione "Continuar" para cerrarla y seguir avanzando. El día de
inicio permanece marcado durante toda la navegación, evitando que
se pueda marcar otro por error.

Para consultar la agenda de un recurso, use el menú "Ver" y
seleccione "Agenda del Recurso". Elija el tipo de recurso y su
nombre para ver todos los eventos asociados.

Para exportar o importar datos, use las opciones del menú
"Archivo". Para eliminar todos los eventos y empezar de cero,
seleccione "Resetear Base de Datos" en el mismo menú.

## 7. Conclusiones

El desarrollo de este proyecto permitió aplicar y consolidar
conceptos fundamentales de programación, incluyendo el manejo
de estructuras de datos, la persistencia de información, el
diseño de interfaces de usuario y la implementación de algoritmos
de búsqueda. La organización modular del código facilita su
mantenimiento y extensión futura.

Python como lenguaje de programación, combinada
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

## 8. Referencias

- Documentación oficial de Python: https://docs.python.org/3/
- Documentación de Tkinter: https://docs.python.org/3/library/tkinter.html
- Documentación de SQLite: https://docs.python.org/3/library/sqlite3.html
- Guía de entrega del proyecto: https://github.com/matcom/programming


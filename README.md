# Gestor de Eventos Hospitalarios

## Descripción del Proyecto

**Gestor de Eventos Hospitalarios** es una aplicación de escritorio desarrollada en Python con interfaz gráfica (Tkinter) que permite administrar y organizar los eventos médicos de un hospital a través de un calendario interactivo. La aplicación facilita la programación de consultas, cirugías, emergencias, chequeos, terapias y exámenes médicos, gestionando de forma automática la disponibilidad de doctores, enfermeras y recursos hospitalarios.

El sistema utiliza una base de datos SQLite para la persistencia de datos, lo que permite almacenar, consultar y eliminar eventos de manera eficiente sin necesidad de un servidor externo.

---

## Características Principales

- **Calendario interactivo**: Visualización mensual con navegación entre meses y años (2020-2030).
- **Gestión de eventos**: Creación de eventos médicos con asignación dinámica de personal y recursos según el tipo de evento.
- **Control de disponibilidad**: El sistema verifica automáticamente la disponibilidad de doctores, enfermeras y recursos para cada día, evitando conflictos de asignación.
- **Tipos de eventos soportados**:
  - Consulta general
  - Cirugía programada
  - Emergencia
  - Chequeo rutinario
  - Terapia
  - Exámenes Médicos
- **Eliminación de eventos**: Interfaz dedicada para seleccionar y eliminar eventos de un día específico.
- **Estadísticas**: Visualización del total de eventos, eventos por tipo y doctores más ocupados.
- **Indicadores visuales**: Los días con eventos se resaltan en verde en el calendario; tooltips muestran un resumen al pasar el cursor.
- **Navegación por día**: Botón "Día Siguiente" para avanzar día a día, con gestión automática de eventos pendientes.
- **Base de datos local**: Almacenamiento persistente con SQLite, sin dependencias externas.

---

## Requisitos del Sistema

### Software necesario

| Requisito | Versión mínima |
|-----------|---------------|
| Python    | 3.8 o superior |
| Tkinter   | Incluido con Python (paquete estándar) |
| SQLite3   | Incluido con Python (paquete estándar) |

### Sistemas operativos compatibles

- Windows 10 / 11
- macOS 10.14 o superior
- Linux (con soporte para Tkinter)

> **Nota**: En algunas distribuciones de Linux, Tkinter no viene preinstalado. En ese caso, instálelo con:
> ```bash
> # Debian/Ubuntu
> sudo apt-get install python3-tk
>
> # Fedora
> sudo dnf install python3-tkinter
>
> # Arch Linux
> sudo pacman -S tk
> ```

---

## Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/LuisDa04/Proyecto-de-gestor-de-Eventos.git
cd Proyecto-de-gestor-de-Eventos
```

### 2. Verificar la instalación de Python

```bash
python --version
# o
python3 --version
```

Asegúrese de que la versión sea 3.8 o superior.

### 3. Verificar que Tkinter esté disponible

```bash
python -c "import tkinter; print('Tkinter disponible')"
```

Si este comando produce un error, instale Tkinter siguiendo las instrucciones de la sección de requisitos.

---

## Ejecución de la Aplicación

### Ejecutar desde el código fuente

```bash
python main.py
# o
python3 main.py
```

### Generar un ejecutable (opcional)

Si desea crear un ejecutable independiente que no requiera Python instalado:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed main.py
```

El ejecutable generado se encontrará en la carpeta `dist/`.

---

## Guía de Uso

### Ventana Principal - Calendario

Al iniciar la aplicación, se muestra el calendario del mes actual con el título **"Hospital Regional"**.

#### Navegación

- **Selector de mes**: Use el desplegable "Mes" en la parte superior para cambiar el mes.
- **Selector de año**: Use el desplegable "Año" para cambiar el año (rango: 2020-2030).
- **Seleccionar un día**: Haga **clic simple** en cualquier día del calendario. El día seleccionado se resaltará en azul oscuro.
- **Botón "Día Siguiente"**: Avanza la selección al día siguiente. Si el día actual tiene eventos, se abrirá una ventana para gestionar (eliminar) dichos eventos antes de avanzar.

#### Indicadores visuales

- **Fondo blanco**: Día sin eventos.
- **Fondo verde claro**: Día con eventos programados.
- **Fondo azul oscuro con texto blanco**: Día actualmente seleccionado.
- **Tooltip**: Al pasar el cursor sobre un día con eventos, se muestra un resumen con hasta 3 eventos.

---

### Crear un Evento

1. Haga **doble clic** en el día deseado del calendario.
2. Se abrirá la ventana **"Detalles"** con los siguientes campos:

| Campo | Descripción |
|-------|-------------|
| **Evento** | Tipo de evento médico (obligatorio) |
| **Doctor** | Doctor asignado (obligatorio) |
| **Enfermera(s)** | Enfermera(s) asignada(s) (varía según el tipo de evento) |
| **Recurso(s)** | Recurso(s) hospitalario(s) necesario(s) |

3. Seleccione el **tipo de evento**. La interfaz se adaptará automáticamente:

#### Configuración según tipo de evento

| Tipo de Evento | Doctor | Enfermeras | Recurso Principal | Recurso Adicional |
|----------------|--------|------------|-------------------|-------------------|
| Consulta general | 1 | 1 | Consultorio | - |
| Cirugía programada | 1 | 2 | Quirófano | - |
| Emergencia | 1 | 2 | Quirófano/Sala de emergencias | Ambulancia |
| Chequeo rutinario | 1 | 1 | Consultorio | - |
| Terapia | 1 | No requerida | Consultorio | - |
| Exámenes Médicos | 1 | 1 | Consultorio | Equipo médico |

4. Complete todos los campos requeridos.
5. Haga clic en **"Guardar"** para registrar el evento, o **"Cerrar"** para cancelar.

> **Importante**: Solo se muestran los recursos que están disponibles para ese día. Si un doctor, enfermera o recurso ya fue asignado a otro evento en el mismo día, no aparecerá en las listas desplegables.

---

### Eliminar Eventos

Existen dos formas de acceder a la eliminación de eventos:

#### Opción 1: Mediante el botón "Día Siguiente"

1. Seleccione un día que tenga eventos (fondo verde).
2. Presione el botón **"Día Siguiente"**.
3. Si el día seleccionado tiene eventos, se abrirá automáticamente la ventana de eliminación.

#### Ventana de Eliminación

- Se muestra una lista de todos los eventos del día con sus detalles (tipo, doctor, enfermeras, recursos).
- Cada evento tiene un **checkbox** para seleccionarlo.
- Botones disponibles:
  - **"Seleccionar Todos"**: Marca todos los eventos.
  - **"Deseleccionar Todos"**: Desmarca todos los eventos.
  - **"Eliminar"**: Elimina los eventos seleccionados (con confirmación).
  - **"Cancelar"**: Cierra la ventana sin eliminar.

---

### Ver Estadísticas

1. En la barra de menú superior, haga clic en **"Archivo"**.
2. Seleccione **"Ver Estadísticas"**.
3. Se mostrará una ventana con:
   - Total de eventos registrados.
   - Cantidad de eventos por tipo.
   - Los 5 doctores más ocupados (con mayor cantidad de eventos asignados).

---

## Estructura del Proyecto

```
Proyecto-de-gestor-de-Eventos/
|-- main.py            # Punto de entrada de la aplicación y orquestador principal
|-- calendario.py      # Componente de calendario interactivo (interfaz gráfica)
|-- window.py          # Ventana de creación/detalle de eventos
|-- window2.py         # Ventana de eliminación de eventos
|-- database.py        # Gestor de base de datos SQLite
|-- utils.py           # Utilidades compartidas (scroll, centrado de ventanas)
|-- README.md          # Este archivo - documentación del proyecto
```

### Descripción de los Módulos

#### `main.py` - Aplicación Principal
Punto de entrada del sistema. Inicializa la ventana principal, la base de datos y el calendario. Coordina la comunicación entre todos los componentes: creación de eventos, eliminación, carga de datos por mes y visualización de estadísticas.

#### `calendario.py` - Calendario Interactivo
Implementa la clase `CalendarioBasico` que renderiza un calendario mensual con Tkinter. Gestiona la selección de días, doble clic para crear eventos, tooltips informativos, navegación entre meses y la lógica del botón "Día Siguiente".

#### `window.py` - Ventana de Detalle de Eventos
Implementa la clase `VentanaDetalle`, una ventana modal que adapta dinámicamente sus campos según el tipo de evento seleccionado. Gestiona la validación de datos y la asignación de recursos disponibles.

#### `window2.py` - Ventana de Eliminación
Implementa la clase `VentanaEliminarEventos`, una ventana modal con checkboxes que permite seleccionar múltiples eventos para eliminarlos en lote, con confirmación previa.

#### `database.py` - Gestor de Base de Datos
Implementa la clase `DatabaseManager` que encapsula todas las operaciones con SQLite: creación de tablas, inserción de datos iniciales (doctores, enfermeras, recursos), CRUD de eventos, consulta de disponibilidad de recursos y generación de estadísticas.

#### `utils.py` - Utilidades Compartidas
Contiene funciones auxiliares reutilizadas por las ventanas del sistema: `centrar_ventana()` para posicionar ventanas modales centradas respecto al padre, y `crear_frame_scrollable()` para construir áreas desplazables con scrollbar.

---

## Base de Datos

### Esquema de Tablas

#### Tabla `eventos`

| Columna | Tipo | Descripción |
|---------|------|-------------|
| id | INTEGER (PK) | Identificador único del evento |
| año | INTEGER | Año del evento |
| mes | INTEGER | Mes del evento |
| dia | INTEGER | Día del evento |
| tipo_evento | TEXT | Tipo de evento médico |
| doctor | TEXT | Doctor asignado |
| enfermera | TEXT | Primera enfermera asignada |
| enfermera2 | TEXT | Segunda enfermera (si aplica) |
| recurso1 | TEXT | Recurso principal |
| recurso2 | TEXT | Recurso adicional (si aplica) |
| notas | TEXT | Notas adicionales |
| fecha_creacion | TIMESTAMP | Fecha y hora de creación del registro |

#### Tabla `configuraciones`

| Columna | Tipo | Descripción |
|---------|------|-------------|
| id | INTEGER (PK) | Identificador único |
| tipo | TEXT | Tipo de recurso: `doctor`, `enfermera` o `recurso` |
| nombre | TEXT | Nombre del recurso |
| disponible | BOOLEAN | Indica si el recurso está activo (1) o inactivo (0) |

### Datos Iniciales

La base de datos se inicializa automáticamente con los siguientes recursos:

**Doctores:**
- Dr. Juan García
- Dra. María López
- Dr. Carlos Rodríguez
- Dra. Ana Martínez

**Enfermeras:**
- Enf. Rosa González
- Enf. Jorge Pérez
- Enf. Marta Díaz
- Enf. Roberto Castro
- Enf. Patricia Silva
- Enf. Andrés Mora
- Enf. Sandra Rojas
- Enf. Francisco Navarro

**Recursos Hospitalarios:**
- Quirófano 1
- Quirófano 2
- Sala de emergencias
- Consultorio 101
- Consultorio 102
- Equipo de rayos X
- Equipo de ultrasonido
- Ambulancia

---

## Tecnologías Utilizadas

| Tecnología | Uso |
|------------|-----|
| **Python 3** | Lenguaje de programación principal |
| **Tkinter** | Framework para la interfaz gráfica de escritorio |
| **SQLite3** | Motor de base de datos relacional embebido |
| **PyInstaller** | Herramienta para generar ejecutables independientes |

---

## Autores

- **Luis David Gil Quintana** - Desarrollo principal

---

## Licencia

Este proyecto fue desarrollado con fines académicos.

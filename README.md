# Gestor de Eventos Hospitalarios

## Descripcion del Proyecto

**Gestor de Eventos Hospitalarios** es una aplicacion de escritorio desarrollada en Python con interfaz grafica (Tkinter) que permite administrar y organizar los eventos medicos de un hospital a traves de un calendario interactivo. La aplicacion facilita la programacion de consultas, cirugias, emergencias, chequeos, terapias y examenes medicos, gestionando de forma automatica la disponibilidad de doctores, enfermeras y recursos hospitalarios.

El sistema utiliza una base de datos SQLite para la persistencia de datos, lo que permite almacenar, consultar y eliminar eventos de manera eficiente sin necesidad de un servidor externo.

---

## Caracteristicas Principales

- **Calendario interactivo**: Visualizacion mensual con navegacion entre meses y anos (2020-2030).
- **Gestion de eventos**: Creacion de eventos medicos con asignacion dinamica de personal y recursos segun el tipo de evento.
- **Control de disponibilidad**: El sistema verifica automaticamente la disponibilidad de doctores, enfermeras y recursos para cada dia, evitando conflictos de asignacion.
- **Tipos de eventos soportados**:
  - Consulta general
  - Cirugia programada
  - Emergencia
  - Chequeo rutinario
  - Terapia
  - Examenes Medicos
- **Eliminacion de eventos**: Interfaz dedicada para seleccionar y eliminar eventos de un dia especifico.
- **Estadisticas**: Visualizacion del total de eventos, eventos por tipo y doctores mas ocupados.
- **Indicadores visuales**: Los dias con eventos se resaltan en verde en el calendario; tooltips muestran un resumen al pasar el cursor.
- **Navegacion por dia**: Boton "Dia Siguiente" para avanzar dia a dia, con gestion automatica de eventos pendientes.
- **Base de datos local**: Almacenamiento persistente con SQLite, sin dependencias externas.

---

## Requisitos del Sistema

### Software necesario

| Requisito | Version minima |
|-----------|---------------|
| Python    | 3.8 o superior |
| Tkinter   | Incluido con Python (paquete estandar) |
| SQLite3   | Incluido con Python (paquete estandar) |

### Sistemas operativos compatibles

- Windows 10 / 11
- macOS 10.14 o superior
- Linux (con soporte para Tkinter)

> **Nota**: En algunas distribuciones de Linux, Tkinter no viene preinstalado. En ese caso, instalelo con:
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

## Instalacion

### 1. Clonar el repositorio

```bash
git clone https://github.com/LuisDa04/Proyecto-de-gestor-de-Eventos.git
cd Proyecto-de-gestor-de-Eventos
```

### 2. Verificar la instalacion de Python

```bash
python --version
# o
python3 --version
```

Asegurese de que la version sea 3.8 o superior.

### 3. Verificar que Tkinter este disponible

```bash
python -c "import tkinter; print('Tkinter disponible')"
```

Si este comando produce un error, instale Tkinter siguiendo las instrucciones de la seccion de requisitos.

---

## Ejecucion de la Aplicacion

### Ejecutar desde el codigo fuente

```bash
python main.py
# o
python3 main.py
```

### Generar un ejecutable (opcional)

Si desea crear un ejecutable independiente que no requiera Python instalado:

```bash
pip install pyinstaller
pyinstaller main.spec
```

El ejecutable generado se encontrara en la carpeta `dist/`.

---

## Guia de Uso

### Ventana Principal - Calendario

Al iniciar la aplicacion, se muestra el calendario del mes actual con el titulo **"Hospital Regional"**.

#### Navegacion

- **Selector de mes**: Use el desplegable "Mes" en la parte superior para cambiar el mes.
- **Selector de ano**: Use el desplegable "Ano" para cambiar el ano (rango: 2020-2030).
- **Seleccionar un dia**: Haga **clic simple** en cualquier dia del calendario. El dia seleccionado se resaltara en azul oscuro.
- **Boton "Dia Siguiente"**: Avanza la seleccion al dia siguiente. Si el dia actual tiene eventos, se abrira una ventana para gestionar (eliminar) dichos eventos antes de avanzar.

#### Indicadores visuales

- **Fondo blanco**: Dia sin eventos.
- **Fondo verde claro**: Dia con eventos programados.
- **Fondo azul oscuro con texto blanco**: Dia actualmente seleccionado.
- **Tooltip**: Al pasar el cursor sobre un dia con eventos, se muestra un resumen con hasta 3 eventos.

---

### Crear un Evento

1. Haga **doble clic** en el dia deseado del calendario.
2. Se abrira la ventana **"Detalles"** con los siguientes campos:

| Campo | Descripcion |
|-------|-------------|
| **Evento** | Tipo de evento medico (obligatorio) |
| **Doctor** | Doctor asignado (obligatorio) |
| **Enfermera(s)** | Enfermera(s) asignada(s) (varia segun el tipo de evento) |
| **Recurso(s)** | Recurso(s) hospitalario(s) necesario(s) |

3. Seleccione el **tipo de evento**. La interfaz se adaptara automaticamente:

#### Configuracion segun tipo de evento

| Tipo de Evento | Doctor | Enfermeras | Recurso Principal | Recurso Adicional |
|----------------|--------|------------|-------------------|-------------------|
| Consulta general | 1 | 1 | Consultorio | - |
| Cirugia programada | 1 | 2 | Quirofano | - |
| Emergencia | 1 | 2 | Quirofano/Sala de emergencias | Ambulancia |
| Chequeo rutinario | 1 | 1 | Consultorio | - |
| Terapia | 1 | No requerida | Consultorio | - |
| Examenes Medicos | 1 | 1 | Consultorio | Equipo medico |

4. Complete todos los campos requeridos.
5. Haga clic en **"Guardar"** para registrar el evento, o **"Cerrar"** para cancelar.

> **Importante**: Solo se muestran los recursos que estan disponibles para ese dia. Si un doctor, enfermera o recurso ya fue asignado a otro evento en el mismo dia, no aparecera en las listas desplegables.

---

### Eliminar Eventos

Existen dos formas de acceder a la eliminacion de eventos:

#### Opcion 1: Mediante el boton "Dia Siguiente"

1. Seleccione un dia que tenga eventos (fondo verde).
2. Presione el boton **"Dia Siguiente"**.
3. Si el dia seleccionado tiene eventos, se abrira automaticamente la ventana de eliminacion.

#### Ventana de Eliminacion

- Se muestra una lista de todos los eventos del dia con sus detalles (tipo, doctor, enfermeras, recursos).
- Cada evento tiene un **checkbox** para seleccionarlo.
- Botones disponibles:
  - **"Seleccionar Todos"**: Marca todos los eventos.
  - **"Deseleccionar Todos"**: Desmarca todos los eventos.
  - **"Eliminar"**: Elimina los eventos seleccionados (con confirmacion).
  - **"Cancelar"**: Cierra la ventana sin eliminar.

---

### Ver Estadisticas

1. En la barra de menu superior, haga clic en **"Archivo"**.
2. Seleccione **"Ver Estadisticas"**.
3. Se mostrara una ventana con:
   - Total de eventos registrados.
   - Cantidad de eventos por tipo.
   - Los 5 doctores mas ocupados (con mayor cantidad de eventos asignados).

---

## Estructura del Proyecto

```
Proyecto-de-gestor-de-Eventos/
|-- main.py            # Punto de entrada de la aplicacion y orquestador principal
|-- calendario.py      # Componente de calendario interactivo (interfaz grafica)
|-- window.py          # Ventana de creacion/detalle de eventos
|-- window2.py         # Ventana de eliminacion de eventos
|-- database.py        # Gestor de base de datos SQLite
|-- main.spec          # Configuracion de PyInstaller para generar ejecutable
|-- hospital.db        # Base de datos SQLite (se genera automaticamente)
|-- README.md          # Este archivo - documentacion del proyecto
```

### Descripcion de los Modulos

#### `main.py` - Aplicacion Principal
Punto de entrada del sistema. Inicializa la ventana principal, la base de datos y el calendario. Coordina la comunicacion entre todos los componentes: creacion de eventos, eliminacion, carga de datos por mes y visualizacion de estadisticas.

#### `calendario.py` - Calendario Interactivo
Implementa la clase `CalendarioBasico` que renderiza un calendario mensual con Tkinter. Gestiona la seleccion de dias, doble clic para crear eventos, tooltips informativos, navegacion entre meses y la logica del boton "Dia Siguiente".

#### `window.py` - Ventana de Detalle de Eventos
Implementa la clase `VentanaDetalle`, una ventana modal que adapta dinamicamente sus campos segun el tipo de evento seleccionado. Gestiona la validacion de datos y la asignacion de recursos disponibles.

#### `window2.py` - Ventana de Eliminacion
Implementa la clase `VentanaEliminarEventos`, una ventana modal con checkboxes que permite seleccionar multiples eventos para eliminarlos en lote, con confirmacion previa.

#### `database.py` - Gestor de Base de Datos
Implementa la clase `DatabaseManager` que encapsula todas las operaciones con SQLite: creacion de tablas, insercion de datos iniciales (doctores, enfermeras, recursos), CRUD de eventos, consulta de disponibilidad de recursos y generacion de estadisticas.

---

## Base de Datos

### Esquema de Tablas

#### Tabla `eventos`

| Columna | Tipo | Descripcion |
|---------|------|-------------|
| id | INTEGER (PK) | Identificador unico del evento |
| ano | INTEGER | Ano del evento |
| mes | INTEGER | Mes del evento |
| dia | INTEGER | Dia del evento |
| tipo_evento | TEXT | Tipo de evento medico |
| doctor | TEXT | Doctor asignado |
| enfermera | TEXT | Primera enfermera asignada |
| enfermera2 | TEXT | Segunda enfermera (si aplica) |
| recurso1 | TEXT | Recurso principal |
| recurso2 | TEXT | Recurso adicional (si aplica) |
| notas | TEXT | Notas adicionales |
| fecha_creacion | TIMESTAMP | Fecha y hora de creacion del registro |

#### Tabla `configuraciones`

| Columna | Tipo | Descripcion |
|---------|------|-------------|
| id | INTEGER (PK) | Identificador unico |
| tipo | TEXT | Tipo de recurso: `doctor`, `enfermera` o `recurso` |
| nombre | TEXT | Nombre del recurso |
| disponible | BOOLEAN | Indica si el recurso esta activo (1) o inactivo (0) |

### Datos Iniciales

La base de datos se inicializa automaticamente con los siguientes recursos:

**Doctores:**
- Dr. Juan Garcia
- Dra. Maria Lopez
- Dr. Carlos Rodriguez
- Dra. Ana Martinez

**Enfermeras:**
- Enf. Rosa Gonzalez
- Enf. Jorge Perez
- Enf. Marta Diaz
- Enf. Roberto Castro
- Enf. Patricia Silva
- Enf. Andres Mora
- Enf. Sandra Rojas
- Enf. Francisco Navarro

**Recursos Hospitalarios:**
- Quirofano 1
- Quirofano 2
- Sala de emergencias
- Consultorio 101
- Consultorio 102
- Equipo de rayos X
- Equipo de ultrasonido
- Ambulancia

---

## Tecnologias Utilizadas

| Tecnologia | Uso |
|------------|-----|
| **Python 3** | Lenguaje de programacion principal |
| **Tkinter** | Framework para la interfaz grafica de escritorio |
| **SQLite3** | Motor de base de datos relacional embebido |
| **PyInstaller** | Herramienta para generar ejecutables independientes |

---

## Autores

- **Luis David Gil Quintana** - Desarrollo principal

---

## Licencia

Este proyecto fue desarrollado con fines academicos.

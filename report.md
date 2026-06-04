# Gestor de Eventos Hospitalarios

## Descripción del Proyecto

**Gestor de Eventos Hospitalarios** es una aplicación de escritorio
desarrollada en Python con interfaz gráfica (Tkinter) que permite
administrar y organizar los eventos médicos de un hospital a través
de un calendario interactivo.

El sistema gestiona la programación de consultas, cirugías,
emergencias, chequeos, terapias y exámenes médicos, verificando
automáticamente la **disponibilidad de recursos por intervalo de
tiempo** (no solo por día), respetando **restricciones del dominio
hospitalario** como co-requisitos (ej. un quirófano requiere 2
enfermeras) y exclusiones mutuas (ej. rayos X y ultrasonido no
pueden usarse juntos).

Además, incorpora un motor de **búsqueda inteligente de horarios**
("Buscar Hueco") que encuentra el próximo intervalo disponible para
un evento, y permite **exportar/importar** el estado completo del
sistema en formato JSON.

---

## Características Principales

- **Calendario interactivo**: Visualización mensual con navegación
  entre meses y años (2020‑2030).
- **Gestión de eventos con horario**: Cada evento tiene hora de
  inicio y fin (granularidad de 30 minutos, de 08:00 a 20:00).
- **Control de disponibilidad por intervalo**: El sistema verifica
  que los recursos no estén ocupados en el mismo horario, no solo
  en el mismo día.
- **Motor de restricciones**: Valida co-requisitos (inclusión) y
  exclusiones mutuas antes de permitir la creación de un evento.
- **Búsqueda automática de horarios** ("Buscar Hueco"): Encuentra
  el próximo slot donde todos los recursos necesarios están libres.
- **Vista de agenda por recurso**: Muestra todos los eventos de un
  doctor, enfermera o recurso específico.
- **Persistencia JSON**: Exporta e importa toda la base de datos
  a/con un archivo JSON estándar.
- **Archivo de datos de ejemplo**: Incluye `example_data.json` con
  7 eventos de demostración.
- **Estadísticas**: Total de eventos, distribución por tipo y
  doctores más ocupados.
- **Eliminación de eventos**: Interfaz con checkboxes para
  selección múltiple y confirmación.
- **Indicadores visuales**: Días con eventos en verde, tooltips
  con resumen al pasar el cursor.

---

## Restricciones del Dominio Hospitalario

El núcleo del proyecto son las reglas de negocio que gobiernan la
asignación de recursos.  Están definidas en `constraints.py` y se
validan automáticamente al guardar cada evento.

### Co‑requisitos (Inclusión)

Un recurso exige que otro recurso complementario también esté
presente en el mismo evento.

| ID | Regla | Ejemplo |
|----|-------|---------|
| `req_quirofano_dos_enfermeras` | Si el evento usa un quirófano (Quirófano 1 o Quirófano 2), deben asignarse **al menos 2 enfermeras**. | Una "Cirugía programada" en Quirófano 1 requiere 2 enfermeras. Si solo se asigna 1, el sistema rechaza el evento. |
| `req_rayosx_doctor_carlos` | El equipo de rayos X solo puede ser operado por el **Dr. Carlos Rodríguez** (radiólogo certificado). | Si se selecciona "Equipo de rayos X" y el doctor es "Dr. Juan García", el sistema rechaza el evento. |
| `req_ultrasonido_doctora_maria` | El equipo de ultrasonido solo puede ser operado por la **Dra. María López** (especialista en imágenes). | Similar al anterior, pero con la Dra. María López. |
| `req_ambulancia_dos_enfermeras` | Si el evento usa la ambulancia, deben asignarse **2 enfermeras** (una para el paciente y otra para el equipo). | Una "Emergencia" con ambulancia requiere 2 enfermeras. |
| `req_consultorio_una_enfermera` | Todo consultorio requiere **al menos 1 enfermera** para asistir al doctor. | Una "Consulta general" en Consultorio 101 sin enfermera es rechazada. |

### Exclusiones Mutuas

Ciertos recursos no pueden coexistir en un mismo evento por razones
de seguridad, disponibilidad o política interna.

| ID | Regla | Ejemplo |
|----|-------|---------|
| `exc_quirofano_consultorio` | Un quirófano y un consultorio **no pueden usarse en el mismo evento** (son espacios mutuamente excluyentes). | Asignar "Quirófano 1" y "Consultorio 101" al mismo evento es rechazado. |
| `exc_rayosx_ultrasonido` | Los equipos de rayos X y ultrasonido **no pueden usarse juntos** por protocolo de seguridad. | Asignar ambos equipos al mismo "Examenes Medicos" es rechazado. |
| `exc_ambulancia_rayosx` | La ambulancia no puede estar asignada al mismo tiempo que el equipo de rayos X (debe estar disponible para emergencias externas). | Asignar "Ambulancia" y "Equipo de rayos X" al mismo evento es rechazado. |

---

## Tipos de Evento y Recursos Asociados

| Tipo de Evento | Doctor | Enfermeras | Recurso Principal | Recurso Adicional |
|----------------|--------|------------|-------------------|-------------------|
| Consulta general | 1 | 1 | Consultorio | — |
| Cirugía programada | 1 | 2 | Quirófano | — |
| Emergencia | 1 | 2 | Quirófano / Sala de emergencias | Ambulancia |
| Chequeo rutinario | 1 | 1 | Consultorio | — |
| Terapia | 1 | No requerida | Consultorio | — |
| Exámenes Médicos | 1 | 1 | Consultorio | Equipo médico |

---

## Requisitos del Sistema

### Software necesario

| Requisito | Versión mínima |
|-----------|---------------|
| Python | 3.8 o superior |
| Tkinter | Incluido con Python |
| SQLite3 | Incluido con Python |

### Sistemas operativos compatibles

- Windows 10 / 11
- macOS 10.14 o superior
- Linux (con soporte para Tkinter)

> **Nota**: En Linux, si Tkinter no viene preinstalado:
> ```bash
> sudo apt-get install python3-tk        # Debian/Ubuntu
> sudo dnf install python3-tkinter       # Fedora
> sudo pacman -S tk                      # Arch
> ```

---

## Instalación

```bash
git clone https://github.com/LuisDa04/Proyecto-de-gestor-de-Eventos.git
cd Proyecto-de-gestor-de-Eventos
python --version    # Debe ser 3.8+
```

Verificar Tkinter:
```bash
python -c "import tkinter; print('OK')"
```

---

## Ejecución

```bash
python main.py
```

La base de datos SQLite se crea automáticamente en la primera
ejecución.

Para cargar los datos de ejemplo desde el menú:
**Archivo → Importar desde JSON** → seleccionar `example_data.json`.

---

## Guía de Uso

### Ventana Principal

Al iniciar se muestra el calendario del mes actual con el título
**"Hospital Regional"**.

#### Navegación

- **Selector de mes/año**: Cambia la vista del calendario.
- **Clic simple**: Selecciona un día (se resalta en azul oscuro).
- **Doble clic**: Abre la ventana de creación de evento para ese día.
- **Tooltip**: Al pasar el cursor sobre un día con eventos, muestra
  un resumen con horario y doctor.
- **Botón "Día Siguiente"**: Avanza al día siguiente. Si el día
  actual tiene eventos, abre la ventana de eliminación.

### Crear un Evento (Doble Clic)

1. Seleccione el **tipo de evento**.
2. Seleccione la **hora de inicio** y **hora de fin** del evento.
   (horario hospitalario: 08:00‑20:00, intervalos de 30 min).
3. Si no sabe qué horario elegir, presione **"🔍 Buscar Hueco
   Disponible"** para que el sistema sugiera el próximo intervalo
   donde todos los recursos necesarios estén libres.
4. Seleccione el **doctor**, **enfermera(s)** y **recurso(s)**.
   Las listas se filtran automáticamente según el horario escogido.
5. Presione **"Guardar"**.
6. El sistema valida las restricciones del dominio antes de guardar.
   Si algo no cumple las reglas, muestra un mensaje de error claro.

### Ver Agenda de un Recurso

**Ver → Agenda del Recurso**

Seleccione el tipo de recurso (doctor, enfermera, recurso) y el
nombre.  La ventana muestra todos los eventos en los que participa,
ordenados por fecha y hora.

### Exportar / Importar JSON

- **Archivo → Exportar a JSON**: Guarda toda la base de datos
  (eventos + configuración de recursos) en un archivo JSON.
- **Archivo → Importar desde JSON**: Carga un archivo JSON y
  reemplaza los datos actuales.  Útil para cambiar entre dominios
  o restaurar copias de seguridad.

### Eliminar Eventos

- **Opción 1**: Seleccione un día con eventos → presione
  **"Día Siguiente"** → se abre la ventana de eliminación.
- Seleccione los eventos con checkboxes → **"Eliminar"** (con
  confirmación).

### Estadísticas

**Archivo → Ver Estadísticas**: Muestra total de eventos,
distribución por tipo y doctores más ocupados.

---

## Estructura del Proyecto

```
Proyecto-de-gestor-de-Eventos/
├── main.py                # Punto de entrada y orquestador
├── calendario.py          # Calendario interactivo (GUI)
├── window.py              # Ventana de creación de eventos
├── window2.py             # Ventana de eliminación de eventos
├── database.py            # Gestor de base de datos SQLite
├── constraints.py         # Motor de restricciones del dominio
├── json_handler.py        # Exportación/importación JSON
├── resource_view.py       # Vista de agenda de un recurso
├── utils.py               # Utilidades compartidas
├── example_data.json      # Archivo de datos de ejemplo
├── README.md              # Documentación del proyecto
└── Proyecto 1.md          # Enunciado original del proyecto
```

### Descripción de los Módulos

| Módulo | Propósito |
|--------|-----------|
| `main.py` | Inicializa la ventana, menú, BD y calendario. Coordina todos los componentes. |
| `calendario.py` | Renderiza el calendario mensual. Navegación, tooltips, selección de días. |
| `window.py` | Ventana de creación de eventos con time‑pickers, filtrado dinámico, validación de restricciones y botón "Buscar Hueco". |
| `window2.py` | Ventana de eliminación múltiple con checkboxes. |
| `database.py` | CRUD de eventos, migración de esquema, control de disponibilidad por intervalo de tiempo, búsqueda de huecos y estadísticas. |
| `constraints.py` | Define y evalúa las reglas de co‑requisito y exclusión mutua. |
| `json_handler.py` | Serializa/deserializa el estado completo de la app a/desde JSON. |
| `resource_view.py` | Ventana que muestra la agenda completa de un doctor, enfermera o recurso. |
| `utils.py` | Funciones auxiliares: centrar ventanas, crear áreas scrollables. |

---

## Base de Datos

### Esquema

#### Tabla `eventos`

| Columna | Tipo | Descripción |
|---------|------|-------------|
| id | INTEGER (PK) | Identificador único |
| año | INTEGER | Año del evento |
| mes | INTEGER | Mes del evento |
| dia | INTEGER | Día del evento |
| hora_inicio | TEXT | Hora de inicio (HH:MM) |
| hora_fin | TEXT | Hora de fin (HH:MM) |
| tipo_evento | TEXT | Tipo de evento médico |
| doctor | TEXT | Doctor asignado |
| enfermera | TEXT | Primera enfermera |
| enfermera2 | TEXT | Segunda enfermera (si aplica) |
| recurso1 | TEXT | Recurso principal |
| recurso2 | TEXT | Recurso adicional (si aplica) |
| notas | TEXT | Notas adicionales |
| fecha_creacion | TIMESTAMP | Fecha de creación del registro |

#### Tabla `configuraciones`

| Columna | Tipo | Descripción |
|---------|------|-------------|
| id | INTEGER (PK) | Identificador único |
| tipo | TEXT | Tipo: `doctor`, `enfermera` o `recurso` |
| nombre | TEXT | Nombre del recurso |
| disponible | BOOLEAN | Activo (1) o inactivo (0) |

### Datos Iniciales

**Doctores:**
- Dr. Juan García, Dra. María López, Dr. Carlos Rodríguez,
  Dra. Ana Martínez

**Enfermeras:**
- Enf. Rosa González, Enf. Jorge Pérez, Enf. Marta Díaz,
  Enf. Roberto Castro, Enf. Patricia Silva, Enf. Andrés Mora,
  Enf. Sandra Rojas, Enf. Francisco Navarro

**Recursos:**
- Quirófano 1, Quirófano 2, Sala de emergencias, Consultorio 101,
  Consultorio 102, Equipo de rayos X, Equipo de ultrasonido,
  Ambulancia

---

## Tecnologías Utilizadas

| Tecnología | Uso |
|------------|-----|
| **Python 3.13** | Lenguaje principal |
| **Tkinter** | Interfaz gráfica de escritorio |
| **SQLite3** | Base de datos relacional embebida |
| **JSON** | Formato de exportación/importación |
| **datetime** | Manipulación de fechas y horas |

---

## Archivo de Datos de Ejemplo

`example_data.json` contiene 7 eventos de demostración que ilustran
el uso del sistema:

- **4 jun 2026**: Consulta general (08:00‑09:00), Cirugía programada
  (09:30‑12:00, con 2 enfermeras), Chequeo rutinario (10:00‑10:30)
- **5 jun 2026**: Consulta general (08:00‑09:00), Exámenes Médicos
  con rayos X (09:00‑10:00), Terapia (11:00‑11:30)
- **6 jun 2026**: Emergencia con ambulancia (14:00‑16:00, con
  2 enfermeras)

Para cargarlo: **Archivo → Importar desde JSON** → seleccionar
`example_data.json`.

---

## Licencia

Proyecto desarrollado con fines académicos.

## Autores

- **Luis David Gil Quintana** — Desarrollo principal

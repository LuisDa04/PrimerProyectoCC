"""
Gestor de base de datos SQLite para el sistema de eventos hospitalarios.

Maneja el esquema, la migración de datos, las operaciones CRUD
de eventos, el control de disponibilidad de recursos con resolución
de conflictos por intervalo de tiempo, y la búsqueda automática
de huecos en la agenda.
"""

import json
import sqlite3
from datetime import datetime, timedelta, date

# ---------------------------------------------------------------------------
# Constantes del hospital
# ---------------------------------------------------------------------------
HORA_APERTURA = 8       # 08:00
HORA_CIERRE = 20        # 20:00
SLOT_MINUTOS = 30       # granularidad de la agenda
DURACION_DEFECTO = 60   # minutos por defecto para nuevos eventos

DURACION_POR_TIPO = {
    "Consulta general":  30,
    "Cirugía programada": 120,
    "Emergencia":        60,
    "Chequeo rutinario": 30,
    "Terapia":           45,
    "Examenes Medicos":  60,
}


# ---------------------------------------------------------------------------
# Funciones auxiliares de tiempo
# ---------------------------------------------------------------------------

def hora_a_minutos(hora_str):
    """Convierte 'HH:MM' a minutos desde la medianoche."""
    if not hora_str or ":" not in hora_str:
        return 0
    h, m = map(int, hora_str.split(":"))
    return h * 60 + m


def minutos_a_hora(minutos):
    """Convierte minutos desde la medianoche a 'HH:MM'."""
    return f"{minutos // 60:02d}:{minutos % 60:02d}"


def horarios_se_superponen(inicio1, fin1, inicio2, fin2):
    """
    Retorna True si dos intervalos [inicio, fin) se superponen.
    Los parámetros son strings 'HH:MM'.
    """
    return hora_a_minutos(inicio1) < hora_a_minutos(fin2) and \
           hora_a_minutos(fin1) > hora_a_minutos(inicio2)


# ---------------------------------------------------------------------------
# DatabaseManager
# ---------------------------------------------------------------------------

class DatabaseManager:
    """Encapsula todas las operaciones contra la base de datos SQLite."""

    def __init__(self, db_name="calendario_hospital.db"):
        self.db_name = db_name
        self.init_database()

    # ── Conexión ────────────────────────────────────────────────────────

    def get_connection(self):
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row
        return conn

    # ── Inicialización y migración ──────────────────────────────────────

    def init_database(self):
        """Crea las tablas si no existen y ejecuta migraciones pendientes."""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # Tabla de eventos con columnas de tiempo desde el inicio
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS eventos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    año INTEGER NOT NULL,
                    mes INTEGER NOT NULL,
                    dia INTEGER NOT NULL,
                    hora_inicio TEXT DEFAULT '08:00',
                    hora_fin TEXT DEFAULT '09:00',
                    tipo_evento TEXT NOT NULL,
                    doctor TEXT,
                    enfermera TEXT,
                    enfermera2 TEXT,
                    recurso1 TEXT,
                    recurso2 TEXT,
                    notas TEXT,
                    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            # Tabla de configuración (doctores, enfermeras, recursos)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS configuraciones (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tipo TEXT NOT NULL,
                    nombre TEXT NOT NULL,
                    disponible BOOLEAN DEFAULT 1
                )
            """)

            # Migración: agregar columnas de tiempo si la tabla ya existía
            cursor.execute("PRAGMA table_info(eventos)")
            columnas = {row[1] for row in cursor.fetchall()}
            if "hora_inicio" not in columnas:
                cursor.execute(
                    "ALTER TABLE eventos ADD COLUMN hora_inicio TEXT DEFAULT '08:00'"
                )
            if "hora_fin" not in columnas:
                cursor.execute(
                    "ALTER TABLE eventos ADD COLUMN hora_fin TEXT DEFAULT '09:00'"
                )

            # Tabla de estado del calendario (persiste entre sesiones)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS estado_calendario (
                    clave TEXT PRIMARY KEY,
                    valor TEXT NOT NULL
                )
            """)

            self._insertar_datos_iniciales(cursor)
            conn.commit()

    # ── Datos iniciales ─────────────────────────────────────────────────

    def _insertar_datos_iniciales(self, cursor):
        """Puebla la tabla de configuraciones si está vacía."""
        cursor.execute("SELECT COUNT(*) FROM configuraciones WHERE tipo = 'doctor'")
        if cursor.fetchone()[0] > 0:
            return

        doctores = [
            "Dr. Juan García", "Dra. María López",
            "Dr. Carlos Rodríguez", "Dra. Ana Martínez",
        ]
        for d in doctores:
            cursor.execute(
                "INSERT INTO configuraciones (tipo, nombre) VALUES (?, ?)",
                ("doctor", d),
            )

        enfermeras = [
            "Enf. Rosa González", "Enf. Jorge Pérez", "Enf. Marta Díaz",
            "Enf. Roberto Castro", "Enf. Patricia Silva", "Enf. Andrés Mora",
            "Enf. Sandra Rojas", "Enf. Francisco Navarro",
        ]
        for e in enfermeras:
            cursor.execute(
                "INSERT INTO configuraciones (tipo, nombre) VALUES (?, ?)",
                ("enfermera", e),
            )

        recursos = [
            "Quirófano 1", "Quirófano 2", "Sala de emergencias",
            "Consultorio 101", "Consultorio 102", "Equipo de rayos X",
            "Equipo de ultrasonido", "Ambulancia",
        ]
        for r in recursos:
            cursor.execute(
                "INSERT INTO configuraciones (tipo, nombre) VALUES (?, ?)",
                ("recurso", r),
            )

    # ── Conversión de fila a dict ───────────────────────────────────────

    @staticmethod
    def _row_a_evento_dict(row):
        """Convierte una fila sqlite3.Row a un diccionario con la estructura
        que espera el resto de la aplicación."""
        evento = {
            "id": row["id"],
            "año": row["año"],
            "mes": row["mes"],
            "dia": row["dia"],
            "evento": row["tipo_evento"],
            "doctor": row["doctor"],
            "notas": row["notas"],
            "hora_inicio": row["hora_inicio"],
            "hora_fin": row["hora_fin"],
        }

        enfermeras = []
        if row["enfermera"]:
            enfermeras.append(row["enfermera"])
        if row["enfermera2"]:
            enfermeras.append(row["enfermera2"])
        if len(enfermeras) == 1:
            evento["enfermera"] = enfermeras[0]
        elif len(enfermeras) > 1:
            evento["enfermeras"] = enfermeras

        recursos = []
        if row["recurso1"]:
            recursos.append(row["recurso1"])
        if row["recurso2"]:
            recursos.append(row["recurso2"])
        if len(recursos) == 1:
            evento["recurso"] = recursos[0]
        elif len(recursos) > 1:
            evento["recursos"] = recursos

        return evento

    # ── CRUD ────────────────────────────────────────────────────────────

    def guardar_evento(self, año, mes, dia, datos_evento):
        """
        Guarda un nuevo evento en la BD.

        ``datos_evento`` debe contener:
            evento, doctor, hora_inicio, hora_fin
        y opcionalmente: enfermera, enfermera2, enfermeras (lista),
                        recurso, recurso2, recursos (lista), notas.
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()

            tipo_evento = datos_evento.get("evento", "")
            doctor = datos_evento.get("doctor", "")
            hora_inicio = datos_evento.get("hora_inicio", "08:00")
            hora_fin = datos_evento.get("hora_fin", "09:00")

            enfermera = datos_evento.get("enfermera", "")
            enfermera2 = datos_evento.get("enfermera2", "")
            if "enfermeras" in datos_evento and isinstance(
                datos_evento["enfermeras"], list
            ):
                if len(datos_evento["enfermeras"]) > 0:
                    enfermera = datos_evento["enfermeras"][0]
                if len(datos_evento["enfermeras"]) > 1:
                    enfermera2 = datos_evento["enfermeras"][1]

            recurso1 = datos_evento.get("recurso", "")
            recurso2 = datos_evento.get("recurso2", "")
            if "recursos" in datos_evento and isinstance(
                datos_evento["recursos"], list
            ):
                if len(datos_evento["recursos"]) > 0:
                    recurso1 = datos_evento["recursos"][0]
                if len(datos_evento["recursos"]) > 1:
                    recurso2 = datos_evento["recursos"][1]

            notas = datos_evento.get("notas", "")

            cursor.execute(
                """
                INSERT INTO eventos
                (año, mes, dia, hora_inicio, hora_fin, tipo_evento, doctor,
                 enfermera, enfermera2, recurso1, recurso2, notas)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    año, mes, dia, hora_inicio, hora_fin, tipo_evento,
                    doctor, enfermera, enfermera2, recurso1, recurso2, notas,
                ),
            )
            conn.commit()
            return cursor.lastrowid

    def eliminar_eventos_por_ids(self, ids):
        """Elimina varios eventos por sus IDs. Retorna la cantidad borrada."""
        if not ids:
            return 0
        with self.get_connection() as conn:
            cursor = conn.cursor()
            placeholders = ",".join("?" * len(ids))
            cursor.execute(
                f"DELETE FROM eventos WHERE id IN ({placeholders})", ids
            )
            conn.commit()
            return cursor.rowcount

    def eliminar_evento_por_id(self, id_evento):
        """Elimina un solo evento por su ID. Retorna True si se borró."""
        return self.eliminar_eventos_por_ids([id_evento]) > 0

    def obtener_eventos_no_consumados(self, dias_visitados):
        """
        Retorna todos los eventos cuya fecha NO está en *dias_visitados*.
        *dias_visitados* es un set de tuplas (año, mes, dia).
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM eventos ORDER BY año, mes, dia, hora_inicio"
            )
            todos = [self._row_a_evento_dict(row) for row in cursor.fetchall()]
        return [
            ev for ev in todos
            if (ev["año"], ev["mes"], ev["dia"]) not in dias_visitados
        ]

    def reset_database(self):
        """Elimina todos los eventos y el estado del calendario."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM eventos")
            cursor.execute("DELETE FROM estado_calendario")
            conn.commit()
            return cursor.rowcount

    def guardar_estado_calendario(self, dia_inicio, dia_sgte_pos, dias_visitados):
        """Persiste el estado visual del calendario en la BD."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM estado_calendario")
            if dia_inicio:
                cursor.execute(
                    "INSERT INTO estado_calendario (clave, valor) VALUES (?, ?)",
                    ("dia_inicio", f"{dia_inicio[0]}-{dia_inicio[1]:02d}-{dia_inicio[2]:02d}"),
                )
            if dia_sgte_pos:
                cursor.execute(
                    "INSERT INTO estado_calendario (clave, valor) VALUES (?, ?)",
                    ("dia_sgte_pos", f"{dia_sgte_pos[0]}-{dia_sgte_pos[1]:02d}-{dia_sgte_pos[2]:02d}"),
                )
            visitados = json.dumps(sorted(
                f"{a}-{m:02d}-{d:02d}" for a, m, d in dias_visitados
            ))
            cursor.execute(
                "INSERT INTO estado_calendario (clave, valor) VALUES (?, ?)",
                ("dias_visitados", visitados),
            )
            conn.commit()

    def cargar_estado_calendario(self):
        """Recupera el estado visual del calendario desde la BD."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT clave, valor FROM estado_calendario")
            rows = {row["clave"]: row["valor"] for row in cursor.fetchall()}

        def _parse(s):
            if not s:
                return None
            p = s.split("-")
            return (int(p[0]), int(p[1]), int(p[2]))

        return {
            "dia_inicio": _parse(rows.get("dia_inicio")),
            "dia_sgte_pos": _parse(rows.get("dia_sgte_pos")),
            "dias_visitados": {
                tuple(int(x) for x in d.split("-"))
                for d in json.loads(rows.get("dias_visitados", "[]"))
            },
        }

    # ── Consultas ───────────────────────────────────────────────────────

    def obtener_eventos_dia(self, año, mes, dia):
        """Retorna todos los eventos de una fecha específica."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM eventos
                WHERE año = ? AND mes = ? AND dia = ?
                ORDER BY hora_inicio, fecha_creacion
                """,
                (año, mes, dia),
            )
            return [self._row_a_evento_dict(row) for row in cursor.fetchall()]

    def obtener_eventos_mes(self, año, mes):
        """
        Retorna un dict {dia: [eventos]} con todos los eventos
        del mes especificado.
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT * FROM eventos
                WHERE año = ? AND mes = ?
                ORDER BY dia, hora_inicio, fecha_creacion
                """,
                (año, mes),
            )
            eventos_por_dia = {}
            for row in cursor.fetchall():
                dia = row["dia"]
                if dia not in eventos_por_dia:
                    eventos_por_dia[dia] = []
                eventos_por_dia[dia].append(self._row_a_evento_dict(row))
            return eventos_por_dia

    # ── Disponibilidad de recursos con resolución de conflictos ─────────

    def _recursos_ocupados_en_intervalo(
        self, hora_inicio, hora_fin, eventos_del_dia
    ):
        """
        Dada una lista de eventos (con columnas doctor, enfermera, enfermera2,
        recurso1, recurso2, hora_inicio, hora_fin) retorna los conjuntos de
        doctores, enfermeras y recursos ocupados en [hora_inicio, hora_fin).
        Método compartido para evitar duplicación de lógica.
        """
        docs = set()
        enf = set()
        rec = set()
        for ev in eventos_del_dia:
            if horarios_se_superponen(hora_inicio, hora_fin, ev["hora_inicio"], ev["hora_fin"]):
                if ev["doctor"]:    docs.add(ev["doctor"])
                if ev["enfermera"]:  enf.add(ev["enfermera"])
                if ev["enfermera2"]: enf.add(ev["enfermera2"])
                if ev["recurso1"]:   rec.add(ev["recurso1"])
                if ev["recurso2"]:   rec.add(ev["recurso2"])
        return docs, enf, rec

    def _recursos_ocupados_en_horario(
        self, año, mes, dia, hora_inicio, hora_fin
    ):
        """
        Retorna los conjuntos (doctor, enfermera, recurso) que están
        ocupados en el intervalo [hora_inicio, hora_fin) de la fecha dada.
        Abre su propia conexión (legacy, usado en fallback).
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT doctor, enfermera, enfermera2,
                       recurso1, recurso2, hora_inicio, hora_fin
                FROM eventos
                WHERE año = ? AND mes = ? AND dia = ?
                """,
                (año, mes, dia),
            )
            return self._recursos_ocupados_en_intervalo(
                hora_inicio, hora_fin, cursor.fetchall()
            )

    def obtener_recursos_disponibles(
        self, año, mes, dia, tipo, hora_inicio=None, hora_fin=None
    ):
        """
        Retorna los nombres de los recursos de un *tipo* (doctor | enfermera | recurso)
        que están libres en la fecha y opcionalmente en el intervalo horario.

        Si no se proporciona hora_inicio/hora_fin, filtra por día completo
        (comportamiento legacy).
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT nombre FROM configuraciones
                WHERE tipo = ? AND disponible = 1
                ORDER BY nombre
                """,
                (tipo,),
            )
            todos = [row[0] for row in cursor.fetchall()]

            if hora_inicio and hora_fin:
                cursor.execute(
                    """
                    SELECT doctor, enfermera, enfermera2, recurso1, recurso2,
                           hora_inicio, hora_fin
                    FROM eventos
                    WHERE año = ? AND mes = ? AND dia = ?
                    """,
                    (año, mes, dia),
                )
                docs_ocup, enf_ocup, rec_ocup = \
                    self._recursos_ocupados_en_intervalo(
                        hora_inicio, hora_fin, cursor.fetchall()
                    )
                if tipo == "doctor":
                    return [r for r in todos if r not in docs_ocup]
                elif tipo == "enfermera":
                    return [r for r in todos if r not in enf_ocup]
                else:
                    return [r for r in todos if r not in rec_ocup]

            # Fallback: filtrar por día completo
            if tipo == "doctor":
                cursor.execute(
                    """
                    SELECT DISTINCT doctor FROM eventos
                    WHERE año = ? AND mes = ? AND dia = ? AND doctor IS NOT NULL
                    """,
                    (año, mes, dia),
                )
            elif tipo == "enfermera":
                cursor.execute(
                    """
                    SELECT DISTINCT enfermera FROM eventos
                    WHERE año = ? AND mes = ? AND dia = ? AND enfermera IS NOT NULL
                    UNION
                    SELECT DISTINCT enfermera2 FROM eventos
                    WHERE año = ? AND mes = ? AND dia = ? AND enfermera2 IS NOT NULL
                    """,
                    (año, mes, dia, año, mes, dia),
                )
            else:
                cursor.execute(
                    """
                    SELECT DISTINCT recurso1 FROM eventos
                    WHERE año = ? AND mes = ? AND dia = ? AND recurso1 IS NOT NULL
                    UNION
                    SELECT DISTINCT recurso2 FROM eventos
                    WHERE año = ? AND mes = ? AND dia = ? AND recurso2 IS NOT NULL
                    """,
                    (año, mes, dia, año, mes, dia),
                )

            usados = {row[0] for row in cursor.fetchall() if row[0]}
            return [r for r in todos if r not in usados]

    # ── Agenda de un recurso ────────────────────────────────────────────

    def obtener_agenda_recurso(self, nombre_recurso, tipo_recurso):
        """
        Retorna todos los eventos (ordenados por fecha y hora) en los que
        participa un recurso específico (doctor, enfermera o recurso).

        Para enfermera busca en las columnas enfermera y enfermera2.
        Para recurso busca en las columnas recurso1 y recurso2.
        """
        if tipo_recurso == "enfermera":
            query = """
                SELECT * FROM eventos
                WHERE enfermera = ? OR enfermera2 = ?
                ORDER BY año, mes, dia, hora_inicio
            """
            params = (nombre_recurso, nombre_recurso)
        elif tipo_recurso == "recurso":
            query = """
                SELECT * FROM eventos
                WHERE recurso1 = ? OR recurso2 = ?
                ORDER BY año, mes, dia, hora_inicio
            """
            params = (nombre_recurso, nombre_recurso)
        else:
            query = """
                SELECT * FROM eventos
                WHERE doctor = ?
                ORDER BY año, mes, dia, hora_inicio
            """
            params = (nombre_recurso,)

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            return [self._row_a_evento_dict(row) for row in cursor.fetchall()]

    def listar_todos_recursos(self):
        """
        Retorna una lista de dicts con todos los recursos configurados.
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT tipo, nombre FROM configuraciones
                WHERE disponible = 1
                ORDER BY tipo, nombre
                """
            )
            return [{"tipo": row[0], "nombre": row[1]} for row in cursor.fetchall()]

    # ── Búsqueda Automática de Horarios ("Buscar Hueco") ────────────────

    def buscar_hueco_disponible(
        self,
        recursos_necesarios,
        enfermeras_necesarias=1,
        duracion_minutos=None,
        desde_fecha=None,
        tipo_evento=None,
    ):
        """
        Encuentra el próximo intervalo de tiempo **entre los eventos
        ya existentes** donde todos los *recursos_necesarios* estén
        disponibles y haya al menos *enfermeras_necesarias* libres.

        La duración se determina a partir de *tipo_evento* (si se indica)
        o de *duracion_minutos* (por defecto DURACION_DEFECTO).

        El algoritmo analiza día por día los huecos que dejan los
        eventos ya programados (desde HORA_APERTURA hasta HORA_CIERRE),
        comenzando en *desde_fecha* (hoy si es None).  Busca hasta
        60 días en el futuro.

        Retorna:
            (año, mes, dia, hora_inicio, hora_fin) o None si no encuentra.
        """
        if duracion_minutos is None:
            duracion_minutos = DURACION_POR_TIPO.get(tipo_evento, DURACION_DEFECTO)
        hoy = desde_fecha or datetime.now()
        inicio_busqueda = datetime(hoy.year, hoy.month, hoy.day, HORA_APERTURA, 0)

        for dias_offset in range(60):
            fecha = inicio_busqueda + timedelta(days=dias_offset)
            dia_num = fecha.day
            mes_num = fecha.month
            año_num = fecha.year

            with self.get_connection() as conn:
                cursor = conn.cursor()

                # Eventos para detección de huecos (solo intervalos)
                cursor.execute(
                    """
                    SELECT hora_inicio, hora_fin FROM eventos
                    WHERE año = ? AND mes = ? AND dia = ?
                    ORDER BY hora_inicio
                    """,
                    (año_num, mes_num, dia_num),
                )
                ocupados = [
                    (hora_a_minutos(r[0]), hora_a_minutos(r[1]))
                    for r in cursor.fetchall()
                ]

                # Eventos completos para detección de conflictos de recursos
                cursor.execute(
                    """
                    SELECT doctor, enfermera, enfermera2,
                           recurso1, recurso2, hora_inicio, hora_fin
                    FROM eventos
                    WHERE año = ? AND mes = ? AND dia = ?
                    """,
                    (año_num, mes_num, dia_num),
                )
                eventos_detalle = cursor.fetchall()

            apertura = HORA_APERTURA * 60
            cierre = HORA_CIERRE * 60

            prev_end = apertura

            for ev_ini, ev_fin in ocupados:
                resultado = self._buscar_en_intervalo(
                    año_num, mes_num, dia_num,
                    prev_end, ev_ini,
                    recursos_necesarios, enfermeras_necesarias,
                    duracion_minutos,
                    eventos_detalle,
                )
                if resultado:
                    return resultado
                prev_end = max(prev_end, ev_fin)

            resultado = self._buscar_en_intervalo(
                año_num, mes_num, dia_num,
                prev_end, cierre,
                recursos_necesarios, enfermeras_necesarias,
                duracion_minutos,
                eventos_detalle,
            )
            if resultado:
                return resultado

        return None

    def _buscar_en_intervalo(
        self, año, mes, dia,
        inicio_minutos, fin_minutos,
        recursos_necesarios, enfermeras_necesarias,
        duracion_minutos,
        eventos_del_dia=None,
    ):
        """
        Escanea el intervalo [inicio_minutos, fin_minutos) en saltos de
        SLOT_MINUTOS y retorna el primer (año, mes, dia, h_ini, h_fin)
        donde quepa el evento y los recursos estén disponibles, o None.

        *eventos_del_dia* son las filas de eventos pre-cargadas para
        evitar abrir una conexión por cada slot (rendimiento).
        Si es None, se calcula sobre la marcha (legacy).
        """
        minutos_actual = inicio_minutos
        while minutos_actual + duracion_minutos <= fin_minutos:
            h_ini = minutos_a_hora(minutos_actual)
            h_fin = minutos_a_hora(minutos_actual + duracion_minutos)

            if eventos_del_dia is not None:
                # Usar datos pre-cargados (sin conexión extra)
                docs_ocup = set()
                enf_ocup = set()
                rec_ocup = set()
                for ev in eventos_del_dia:
                    if horarios_se_superponen(h_ini, h_fin, ev["hora_inicio"], ev["hora_fin"]):
                        if ev["doctor"]:          docs_ocup.add(ev["doctor"])
                        if ev["enfermera"]:        enf_ocup.add(ev["enfermera"])
                        if ev["enfermera2"]:       enf_ocup.add(ev["enfermera2"])
                        if ev["recurso1"]:         rec_ocup.add(ev["recurso1"])
                        if ev["recurso2"]:         rec_ocup.add(ev["recurso2"])
            else:
                # Legacy: abrir conexión por slot
                docs_ocup, enf_ocup, rec_ocup = self._recursos_ocupados_en_horario(
                    año, mes, dia, h_ini, h_fin
                )

            recursos_libres = all(r not in rec_ocup for r in recursos_necesarios)
            enf_libres = len(enf_ocup) + enfermeras_necesarias <= 8

            if recursos_libres and enf_libres:
                return (año, mes, dia, h_ini, h_fin)

            minutos_actual += SLOT_MINUTOS

        return None

    # ── Estadísticas ────────────────────────────────────────────────────

    def obtener_estadisticas(self):
        """Retorna un dict con totales, eventos por tipo y doctores."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM eventos")
            total = cursor.fetchone()[0]

            cursor.execute(
                """
                SELECT tipo_evento, COUNT(*) as cantidad
                FROM eventos
                GROUP BY tipo_evento
                ORDER BY cantidad DESC
                """
            )
            por_tipo = dict(cursor.fetchall())

            cursor.execute(
                """
                SELECT doctor, COUNT(*) as cantidad
                FROM eventos
                WHERE doctor IS NOT NULL
                GROUP BY doctor
                ORDER BY cantidad DESC
                LIMIT 5
                """
            )
            doctores = cursor.fetchall()

            return {
                "total_eventos": total,
                "eventos_por_tipo": por_tipo,
                "doctores_ocupados": doctores,
            }

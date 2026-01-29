import sqlite3
import os
from datetime import datetime

class DatabaseManager:
    def __init__(self, db_name="calendario_hospital.db"):
        self.db_name = db_name
        self.init_database()
    
    def get_connection(self):
        """Crea y retorna una conexión a la base de datos"""
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row  # Para acceder a las columnas por nombre
        return conn
    
    def init_database(self):
        """Inicializa la base de datos con las tablas necesarias"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Tabla de eventos
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS eventos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    año INTEGER NOT NULL,
                    mes INTEGER NOT NULL,
                    dia INTEGER NOT NULL,
                    tipo_evento TEXT NOT NULL,
                    doctor TEXT,
                    enfermera TEXT,
                    enfermera2 TEXT,
                    recurso1 TEXT,
                    recurso2 TEXT,
                    notas TEXT,
                    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Tabla para configuraciones (doctores, enfermeras, recursos)
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS configuraciones (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    tipo TEXT NOT NULL,
                    nombre TEXT NOT NULL,
                    disponible BOOLEAN DEFAULT 1
                )
            ''')
            
            # Insertar datos iniciales si la tabla está vacía
            self.insertar_datos_iniciales(cursor)
            
            conn.commit()
    
    def insertar_datos_iniciales(self, cursor):
        """Inserta datos iniciales en la base de datos"""
        # Verificar si ya hay datos
        cursor.execute("SELECT COUNT(*) FROM configuraciones WHERE tipo = 'doctor'")
        if cursor.fetchone()[0] == 0:
            # Doctores
            doctores = ["Dr. Juan García", "Dra. María López", 
                       "Dr. Carlos Rodríguez", "Dra. Ana Martínez"]
            for doctor in doctores:
                cursor.execute("INSERT INTO configuraciones (tipo, nombre) VALUES (?, ?)", 
                             ("doctor", doctor))
            
            # Enfermeras
            enfermeras = ["Enf. Rosa González", "Enf. Jorge Pérez", "Enf. Marta Díaz",
                         "Enf. Roberto Castro", "Enf. Patricia Silva", "Enf. Andrés Mora",
                         "Enf. Sandra Rojas", "Enf. Francisco Navarro"]
            for enfermera in enfermeras:
                cursor.execute("INSERT INTO configuraciones (tipo, nombre) VALUES (?, ?)", 
                             ("enfermera", enfermera))
            
            # Recursos
            recursos = ["Quirófano 1", "Quirófano 2", "Sala de emergencias", 
                       "Consultorio 101", "Consultorio 102", "Equipo de rayos X", 
                       "Equipo de ultrasonido", "Ambulancia"]
            for recurso in recursos:
                cursor.execute("INSERT INTO configuraciones (tipo, nombre) VALUES (?, ?)", 
                             ("recurso", recurso))
    
    def guardar_evento(self, año, mes, dia, datos_evento):
        """Guarda un evento en la base de datos"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Preparar datos para la inserción
            tipo_evento = datos_evento.get("evento", "")
            doctor = datos_evento.get("doctor", "")
            enfermera = datos_evento.get("enfermera", "")
            enfermera2 = datos_evento.get("enfermera2", "")
            recurso1 = datos_evento.get("recurso", "")
            recurso2 = datos_evento.get("recurso2", "")
            
            # Manejar listas de enfermeras
            if "enfermeras" in datos_evento and isinstance(datos_evento["enfermeras"], list):
                if len(datos_evento["enfermeras"]) > 0:
                    enfermera = datos_evento["enfermeras"][0]
                if len(datos_evento["enfermeras"]) > 1:
                    enfermera2 = datos_evento["enfermeras"][1]
            
            # Manejar listas de recursos
            if "recursos" in datos_evento and isinstance(datos_evento["recursos"], list):
                if len(datos_evento["recursos"]) > 0:
                    recurso1 = datos_evento["recursos"][0]
                if len(datos_evento["recursos"]) > 1:
                    recurso2 = datos_evento["recursos"][1]
            
            notas = ""
            
            cursor.execute('''
                INSERT INTO eventos 
                (año, mes, dia, tipo_evento, doctor, enfermera, enfermera2, recurso1, recurso2, notas)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (año, mes, dia, tipo_evento, doctor, enfermera, enfermera2, recurso1, recurso2, notas))
            
            conn.commit()
            return cursor.lastrowid
    
    def obtener_eventos_dia(self, año, mes, dia):
        """Obtiene todos los eventos de un día específico"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM eventos 
                WHERE año = ? AND mes = ? AND dia = ?
                ORDER BY fecha_creacion
            ''', (año, mes, dia))
            
            eventos = []
            for row in cursor.fetchall():
                evento = {
                    "evento": row["tipo_evento"],
                    "doctor": row["doctor"],
                    "notas": row["notas"]
                }
                
                # Reconstruir enfermeras
                enfermeras = []
                if row["enfermera"]:
                    enfermeras.append(row["enfermera"])
                if row["enfermera2"]:
                    enfermeras.append(row["enfermera2"])
                
                if len(enfermeras) == 1:
                    evento["enfermera"] = enfermeras[0]
                elif len(enfermeras) > 1:
                    evento["enfermeras"] = enfermeras
                
                # Reconstruir recursos
                recursos = []
                if row["recurso1"]:
                    recursos.append(row["recurso1"])
                if row["recurso2"]:
                    recursos.append(row["recurso2"])
                
                if len(recursos) == 1:
                    evento["recurso"] = recursos[0]
                elif len(recursos) > 1:
                    evento["recursos"] = recursos
                
                eventos.append(evento)
            
            return eventos
    
    def obtener_eventos_mes(self, año, mes):
        """Obtiene todos los eventos de un mes específico"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM eventos 
                WHERE año = ? AND mes = ?
                ORDER BY dia, fecha_creacion
            ''', (año, mes))
            
            eventos_por_dia = {}
            for row in cursor.fetchall():
                dia = row["dia"]
                if dia not in eventos_por_dia:
                    eventos_por_dia[dia] = []
                
                evento = {
                    "evento": row["tipo_evento"],
                    "doctor": row["doctor"],
                    "notas": row["notas"]
                }
                
                # Reconstruir enfermeras
                enfermeras = []
                if row["enfermera"]:
                    enfermeras.append(row["enfermera"])
                if row["enfermera2"]:
                    enfermeras.append(row["enfermera2"])
                
                if len(enfermeras) == 1:
                    evento["enfermera"] = enfermeras[0]
                elif len(enfermeras) > 1:
                    evento["enfermeras"] = enfermeras
                
                # Reconstruir recursos
                recursos = []
                if row["recurso1"]:
                    recursos.append(row["recurso1"])
                if row["recurso2"]:
                    recursos.append(row["recurso2"])
                
                if len(recursos) == 1:
                    evento["recurso"] = recursos[0]
                elif len(recursos) > 1:
                    evento["recursos"] = recursos
                
                eventos_por_dia[dia].append(evento)
            
            return eventos_por_dia
    
    def obtener_recursos_disponibles(self, año, mes, dia, tipo_recurso):
        """Obtiene recursos disponibles para un día específico"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Obtener todos los recursos de este tipo
            cursor.execute('''
                SELECT nombre FROM configuraciones 
                WHERE tipo = ? AND disponible = 1
                ORDER BY nombre
            ''', (tipo_recurso,))
            
            todos_recursos = [row[0] for row in cursor.fetchall()]
            
            # Obtener recursos ya usados en este día
            if tipo_recurso == "doctor":
                cursor.execute('''
                    SELECT DISTINCT doctor FROM eventos 
                    WHERE año = ? AND mes = ? AND dia = ? AND doctor IS NOT NULL
                ''', (año, mes, dia))
            elif tipo_recurso == "enfermera":
                cursor.execute('''
                    SELECT DISTINCT enfermera FROM eventos 
                    WHERE año = ? AND mes = ? AND dia = ? AND enfermera IS NOT NULL
                    UNION
                    SELECT DISTINCT enfermera2 FROM eventos 
                    WHERE año = ? AND mes = ? AND dia = ? AND enfermera2 IS NOT NULL
                ''', (año, mes, dia, año, mes, dia))
            else:  # recurso
                cursor.execute('''
                    SELECT DISTINCT recurso1 FROM eventos 
                    WHERE año = ? AND mes = ? AND dia = ? AND recurso1 IS NOT NULL
                    UNION
                    SELECT DISTINCT recurso2 FROM eventos 
                    WHERE año = ? AND mes = ? AND dia = ? AND recurso2 IS NOT NULL
                ''', (año, mes, dia, año, mes, dia))
            
            recursos_usados = [row[0] for row in cursor.fetchall() if row[0]]
            
            # Filtrar recursos disponibles
            recursos_disponibles = [r for r in todos_recursos if r not in recursos_usados]
            
            return recursos_disponibles
    
    def eliminar_evento(self, evento_id):
        """Elimina un evento por su ID"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM eventos WHERE id = ?", (evento_id,))
            conn.commit()
            return cursor.rowcount > 0
    
    def exportar_a_csv(self, archivo="eventos_exportados.csv"):
        """Exporta todos los eventos a un archivo CSV"""
        import csv
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT año, mes, dia, tipo_evento, doctor, enfermera, enfermera2, 
                       recurso1, recurso2, notas, fecha_creacion 
                FROM eventos ORDER BY año, mes, dia
            ''')
            
            with open(archivo, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                # Escribir encabezados
                writer.writerow(['Año', 'Mes', 'Día', 'Evento', 'Doctor', 'Enfermera 1', 
                               'Enfermera 2', 'Recurso 1', 'Recurso 2', 'Notas', 'Fecha Creación'])
                
                # Escribir datos
                for row in cursor.fetchall():
                    writer.writerow([row['año'], row['mes'], row['dia'], row['tipo_evento'],
                                   row['doctor'], row['enfermera'], row['enfermera2'],
                                   row['recurso1'], row['recurso2'], row['notas'], row['fecha_creacion']])
            
            return archivo
    
    def obtener_estadisticas(self):
        """Obtiene estadísticas de uso"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Total de eventos
            cursor.execute("SELECT COUNT(*) FROM eventos")
            total_eventos = cursor.fetchone()[0]
            
            # Eventos por tipo
            cursor.execute('''
                SELECT tipo_evento, COUNT(*) as cantidad 
                FROM eventos 
                GROUP BY tipo_evento 
                ORDER BY cantidad DESC
            ''')
            eventos_por_tipo = dict(cursor.fetchall())
            
            # Doctores más ocupados
            cursor.execute('''
                SELECT doctor, COUNT(*) as cantidad 
                FROM eventos 
                WHERE doctor IS NOT NULL 
                GROUP BY doctor 
                ORDER BY cantidad DESC 
                LIMIT 5
            ''')
            doctores_ocupados = cursor.fetchall()
            
            return {
                "total_eventos": total_eventos,
                "eventos_por_tipo": eventos_por_tipo,
                "doctores_ocupados": doctores_ocupados
            }
    
    def eliminar_eventos_por_dia(self, año, mes, dia, indices=None):
        """Elimina eventos de un día específico"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            if indices is None:
                # Eliminar todos los eventos del día
                cursor.execute('''
                    DELETE FROM eventos 
                    WHERE año = ? AND mes = ? AND dia = ?
                ''', (año, mes, dia))
            else:
                # Obtener IDs de los eventos del día
                cursor.execute('''
                    SELECT id FROM eventos 
                    WHERE año = ? AND mes = ? AND dia = ?
                    ORDER BY fecha_creacion
                ''', (año, mes, dia))
                
                ids = [row[0] for row in cursor.fetchall()]
                
                # Eliminar solo los eventos en los índices especificados
                for i in indices:
                    if i < len(ids):
                        cursor.execute("DELETE FROM eventos WHERE id = ?", (ids[i],))
            
            conn.commit()
            return cursor.rowcount
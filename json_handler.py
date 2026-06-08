"""
Módulo de persistencia JSON.

Permite exportar e importar el estado completo de la aplicación
(eventos + recursos configurados) desde/hacia un archivo JSON.

Funciones principales:
    - exportar_a_json(ruta, db_manager)
    - importar_desde_json(ruta, db_manager)
"""

import json
import os
from datetime import datetime


def serializar_eventos(db_manager):
    """
    Recopila todos los eventos y la configuración de recursos
    desde la base de datos y los retorna como un dict listo
    para serializar a JSON.
    """
    conn = db_manager.get_connection()
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT id, año, mes, dia, hora_inicio, hora_fin,
               tipo_evento, doctor, enfermera, enfermera2,
               recurso1, recurso2, notas, fecha_creacion
        FROM eventos
        ORDER BY año, mes, dia, hora_inicio
        """
    )
    eventos = []
    for row in cursor.fetchall():
        eventos.append(
            {
                "id": row["id"],
                "fecha": f"{row['año']:04d}-{row['mes']:02d}-{row['dia']:02d}",
                "hora_inicio": row["hora_inicio"],
                "hora_fin": row["hora_fin"],
                "tipo_evento": row["tipo_evento"],
                "doctor": row["doctor"],
                "enfermera": row["enfermera"],
                "enfermera2": row["enfermera2"],
                "recurso1": row["recurso1"],
                "recurso2": row["recurso2"],
                "notas": row["notas"],
            }
        )

    cursor.execute(
        """
        SELECT tipo, nombre FROM configuraciones
        WHERE disponible = 1
        ORDER BY tipo, nombre
        """
    )
    configuraciones = {"doctores": [], "enfermeras": [], "recursos": []}
    for row in cursor.fetchall():
        if row["tipo"] == "doctor":
            configuraciones["doctores"].append(row["nombre"])
        elif row["tipo"] == "enfermera":
            configuraciones["enfermeras"].append(row["nombre"])
        elif row["tipo"] == "recurso":
            configuraciones["recursos"].append(row["nombre"])

    conn.close()

    return {
        "meta": {
            "aplicacion": "Gestor de Eventos Hospitalarios",
            "version": "2.0",
            "exportado": datetime.now().isoformat(),
        },
        "configuraciones": configuraciones,
        "eventos": eventos,
    }


def exportar_a_json(ruta, db_manager):
    """
    Exporta toda la base de datos a un archivo JSON en *ruta*.
    """
    datos = serializar_eventos(db_manager)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=2, ensure_ascii=False)
    return True


def importar_desde_json(ruta, db_manager):
    """
    Importa un archivo JSON y reemplaza los datos actuales de la BD
    con los datos del archivo.

    Retorna (exitoso, mensaje).
    """
    if not os.path.exists(ruta):
        return False, f"El archivo '{ruta}' no existe."

    try:
        with open(ruta, "r", encoding="utf-8") as f:
            datos = json.load(f)
    except (json.JSONDecodeError, IOError) as e:
        return False, f"Error al leer el archivo JSON: {e}"

    # ── Validar estructura ANTES de tocar la BD ────────────────────────
    if not isinstance(datos, dict):
        return False, "El archivo JSON no contiene un objeto válido."
    if "eventos" not in datos or not isinstance(datos["eventos"], list):
        return False, (
            "El archivo JSON no contiene la lista de eventos ('eventos')."
        )
    config = datos.get("configuraciones", {})
    if not isinstance(config, dict):
        return False, (
            "El archivo JSON no contiene configuraciones válidas "
            "('configuraciones')."
        )

    conn = db_manager.get_connection()
    cursor = conn.cursor()

    # Limpiar datos existentes
    cursor.execute("DELETE FROM eventos")
    cursor.execute("DELETE FROM configuraciones")
    cursor.execute("DELETE FROM estado_calendario")

    # Insertar configuraciones
    for doctor in datos.get("configuraciones", {}).get("doctores", []):
        cursor.execute(
            "INSERT INTO configuraciones (tipo, nombre) VALUES (?, ?)",
            ("doctor", doctor),
        )
    for enfermera in datos.get("configuraciones", {}).get("enfermeras", []):
        cursor.execute(
            "INSERT INTO configuraciones (tipo, nombre) VALUES (?, ?)",
            ("enfermera", enfermera),
        )
    for recurso in datos.get("configuraciones", {}).get("recursos", []):
        cursor.execute(
            "INSERT INTO configuraciones (tipo, nombre) VALUES (?, ?)",
            ("recurso", recurso),
        )

    # Insertar eventos
    for ev in datos.get("eventos", []):
        año, mes, dia = map(int, ev["fecha"].split("-"))
        cursor.execute(
            """
            INSERT INTO eventos
            (año, mes, dia, hora_inicio, hora_fin, tipo_evento, doctor,
             enfermera, enfermera2, recurso1, recurso2, notas)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                año,
                mes,
                dia,
                ev.get("hora_inicio", "08:00"),
                ev.get("hora_fin", "09:00"),
                ev["tipo_evento"],
                ev.get("doctor", ""),
                ev.get("enfermera", ""),
                ev.get("enfermera2", ""),
                ev.get("recurso1", ""),
                ev.get("recurso2", ""),
                ev.get("notas", ""),
            ),
        )

    conn.commit()
    conn.close()
    return True, f"Importación exitosa: {len(datos.get('eventos', []))} eventos cargados."

"""
Módulo de restricciones del dominio hospitalario.

Define y valida las reglas de negocio que gobiernan cómo se
combinan los recursos en los eventos médicos:

    • Co-requisito (inclusión):
      Cierto recurso exige que otro recurso complementario también
      esté presente en el mismo evento.

    • Exclusión mutua:
      Ciertos recursos no pueden coexistir en un mismo evento por
      razones de seguridad, disponibilidad o política interna.

Cada restricción incluye:
    - id: identificador único
    - descripcion: texto legible para el README / mensajes
    - aplicar(evento): decide si la regla aplica al evento
    - validar(evento): chequea que se cumpla la regla
    - mensaje_error: texto para mostrar al usuario si falla
"""

# ---------------------------------------------------------------------------
# Utilidades internas
# ---------------------------------------------------------------------------

def _recursos_por_patron(recursos, patron):
    """Retorna los recursos de la lista que contienen el subtexto *patron*."""
    return [r for r in recursos if patron in r]

def _tiene_recurso_por_patron(recursos, patron):
    """True si al menos un recurso contiene el subtexto *patron*."""
    return any(patron in r for r in recursos)

def _cantidad_enfermeras(evento):
    """Retorna cuántas enfermeras están asignadas en el evento."""
    if "enfermeras" in evento and isinstance(evento["enfermeras"], list):
        return len(evento["enfermeras"])
    if "enfermera" in evento and evento["enfermera"]:
        return 1
    return 0

# ---------------------------------------------------------------------------
# Reglas de Co-requisito (Inclusión)
# ---------------------------------------------------------------------------

CO_REQUISITE_RULES = [
    {
        "id": "req_quirofano_dos_enfermeras",
        "descripcion": (
            "Si el evento usa un quirófano (Quirófano 1 o Quirófano 2), "
            "deben asignarse al menos 2 enfermeras."
        ),
        "aplica": lambda e: _tiene_recurso_por_patron(e.get("recursos", []), "Quirófano"),
        "valido": lambda e: _cantidad_enfermeras(e) >= 2,
        "mensaje_error": "Los quirófanos requieren 2 enfermeras asignadas.",
    },
    {
        "id": "req_rayosx_doctor_carlos",
        "descripcion": (
            "El equipo de rayos X requiere al Dr. Carlos Rodríguez "
            "(radiólogo certificado)."
        ),
        "aplica": lambda e: _tiene_recurso_por_patron(e.get("recursos", []), "rayos X"),
        "valido": lambda e: e.get("doctor") == "Dr. Carlos Rodríguez",
        "mensaje_error": (
            "El equipo de rayos X solo puede ser operado por "
            "el Dr. Carlos Rodríguez."
        ),
    },
    {
        "id": "req_ultrasonido_doctora_maria",
        "descripcion": (
            "El equipo de ultrasonido requiere a la Dra. María López "
            "(especialista en imágenes)."
        ),
        "aplica": lambda e: _tiene_recurso_por_patron(e.get("recursos", []), "ultrasonido"),
        "valido": lambda e: e.get("doctor") == "Dra. María López",
        "mensaje_error": (
            "El equipo de ultrasonido solo puede ser operado por "
            "la Dra. María López."
        ),
    },
    {
        "id": "req_ambulancia_dos_enfermeras",
        "descripcion": (
            "Si el evento usa la ambulancia, deben asignarse "
            "2 enfermeras (una para el paciente y otra para el equipo)."
        ),
        "aplica": lambda e: _tiene_recurso_por_patron(e.get("recursos", []), "Ambulancia"),
        "valido": lambda e: _cantidad_enfermeras(e) >= 2,
        "mensaje_error": "La ambulancia requiere 2 enfermeras asignadas.",
    },
    {
        "id": "req_consultorio_una_enfermera",
        "descripcion": (
            "Todo consultorio requiere al menos 1 enfermera "
            "para asistir al doctor."
        ),
        "aplica": lambda e: _tiene_recurso_por_patron(e.get("recursos", []), "Consultorio"),
        "valido": lambda e: _cantidad_enfermeras(e) >= 1,
        "mensaje_error": "Los consultorios requieren al menos 1 enfermera asignada.",
    },
]

# ---------------------------------------------------------------------------
# Reglas de Exclusión Mutua
# ---------------------------------------------------------------------------

MUTUAL_EXCLUSION_RULES = [
    {
        "id": "exc_quirofano_consultorio",
        "descripcion": (
            "Un quirófano y un consultorio no pueden usarse "
            "en el mismo evento (son espacios mutuamente excluyentes)."
        ),
        "aplica": lambda e: (
            _tiene_recurso_por_patron(e.get("recursos", []), "Quirófano")
            and _tiene_recurso_por_patron(e.get("recursos", []), "Consultorio")
        ),
        "mensaje_error": (
            "No puedes asignar un quirófano y un consultorio "
            "en el mismo evento."
        ),
    },
    {
        "id": "exc_rayosx_ultrasonido",
        "descripcion": (
            "Los equipos de rayos X y ultrasonido no pueden "
            "usarse juntos por protocolo de seguridad."
        ),
        "aplica": lambda e: (
            _tiene_recurso_por_patron(e.get("recursos", []), "rayos X")
            and _tiene_recurso_por_patron(e.get("recursos", []), "ultrasonido")
        ),
        "mensaje_error": (
            "El equipo de rayos X y el de ultrasonido no pueden "
            "usarse en el mismo evento por seguridad."
        ),
    },
    {
        "id": "exc_ambulancia_rayosx",
        "descripcion": (
            "La ambulancia no puede estar asignada al mismo tiempo "
            "que el equipo de rayos X (la ambulancia debe estar "
            "disponible para emergencias externas)."
        ),
        "aplica": lambda e: (
            _tiene_recurso_por_patron(e.get("recursos", []), "Ambulancia")
            and _tiene_recurso_por_patron(e.get("recursos", []), "rayos X")
        ),
        "mensaje_error": (
            "La ambulancia y el equipo de rayos X no pueden "
            "asignarse en el mismo evento."
        ),
    },
]

# ---------------------------------------------------------------------------
# Validación central
# ---------------------------------------------------------------------------

def validar_restricciones(evento):
    """
    Ejecuta todas las reglas de co-requisito y exclusión mutua
    contra el *evento* (dict con claves: 'recursos', 'enfermeras',
    'enfermera', 'doctor').

    Retorna:
        (valido: bool, errores: list[str])
    """
    errores = []

    for regla in CO_REQUISITE_RULES:
        if regla["aplica"](evento) and not regla["valido"](evento):
            errores.append(regla["mensaje_error"])

    for regla in MUTUAL_EXCLUSION_RULES:
        if regla["aplica"](evento):
            errores.append(regla["mensaje_error"])

    return len(errores) == 0, errores


# ---------------------------------------------------------------------------
# Consulta de recursos requeridos por tipo de evento (para "Buscar Hueco")
# ---------------------------------------------------------------------------

def recursos_requeridos_por_tipo(tipo_evento):
    """
    Dado un tipo de evento (string), retorna los recursos necesarios
    para poder planificarlo.  Usado por el algoritmo de búsqueda de
    huecos para saber qué recursos debe verificar.

    Cada entrada incluye:
        - enfermeras: cantidad de enfermeras necesarias
        - recursos_patron: patrón(es) del recurso primario
        - recursos_patron_secundario: patrón del recurso adicional (o None)
    """
    mapa = {
        "Consulta general":  {"enfermeras": 1, "recursos_patron": "Consultorio", "recursos_patron_secundario": None},
        "Cirugía programada": {"enfermeras": 2, "recursos_patron": "Quirófano", "recursos_patron_secundario": None},
        "Emergencia":         {"enfermeras": 2, "recursos_patron": ["Quirófano", "Sala de emergencias"], "recursos_patron_secundario": "Ambulancia"},
        "Chequeo rutinario":  {"enfermeras": 1, "recursos_patron": "Consultorio", "recursos_patron_secundario": None},
        "Terapia":            {"enfermeras": 0, "recursos_patron": ["Consultorio", "Sala de emergencias"], "recursos_patron_secundario": None},
        "Examenes Medicos":   {"enfermeras": 1, "recursos_patron": "Consultorio", "recursos_patron_secundario": "Equipo"},
    }
    return mapa.get(tipo_evento, {"enfermeras": 0, "recursos_patron": None, "recursos_patron_secundario": None})

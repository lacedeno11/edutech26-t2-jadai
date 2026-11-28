"""Material publicado por materia, lecturas asignadas y refuerzo basado en el boletín."""

import re
import unicodedata
from datetime import timedelta

UMBRAL_REFUERZO = 8

LIBROS = [
    ("LIB-MAT", "Matemáticas en práctica", "Edición de demostración"),
    ("LIB-LEN", "Lecturas y palabras", "Edición de demostración"),
    ("LIB-CIE", "Ciencias en acción", "Edición de demostración"),
]
LIBRO_POR_MATERIA = [
    ("Matemáticas", "LIB-MAT"), ("Lengua", "LIB-LEN"), ("Ciencias", "LIB-CIE"),
]
LECTURAS = [
    ("EST-A", "Guía de fracciones", "LIB-MAT", 42, 45),
    ("EST-A", "Bitácora de lectura", "LIB-LEN", 18, 21),
    ("EST-A", "Diagrama del ciclo del agua", "LIB-CIE", 64, 66),
    ("EST-B", "Práctica de fracciones", "LIB-MAT", 46, 48),
    ("EST-A", "Entrevista sobre el cuidado del agua", "LIB-LEN", 52, 55),
    ("EST-B", "Registro de semillas germinadas", "LIB-CIE", 70, 73),
    ("EST-B", "Reseña de una leyenda ecuatoriana", "LIB-LEN", 40, 43),
]
TEMAS = [
    ("Matemáticas", "Fracciones", "Suma de fracciones con distinto denominador", "LIB-MAT", 42, 45),
    ("Matemáticas", "Problemas", "Resolución de problemas con fracciones", "LIB-MAT", 46, 48),
    ("Lengua", "Lectura", "Identificación de ideas principales", "LIB-LEN", 18, 21),
    ("Lengua", "Exposición", "Organización de una exposición oral", "LIB-LEN", 35, 36),
    ("Ciencias", "Laboratorio", "Registro de observaciones", "LIB-CIE", 28, 30),
    ("Ciencias", "Proyecto", "Etapas del ciclo del agua", "LIB-CIE", 64, 66),
]


def agregar_material_de_muestra(db):
    db.executescript("""
        CREATE TABLE IF NOT EXISTS libros (
            id TEXT PRIMARY KEY, titulo TEXT NOT NULL, edicion TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS libros_por_materia (
            alumno TEXT REFERENCES alumnos(id), materia TEXT, libro TEXT REFERENCES libros(id),
            PRIMARY KEY (alumno, materia, libro)
        );
        CREATE TABLE IF NOT EXISTS lecturas_tarea (
            alumno TEXT, tarea TEXT, libro TEXT REFERENCES libros(id),
            pagina_desde INTEGER NOT NULL CHECK (pagina_desde > 0),
            pagina_hasta INTEGER NOT NULL CHECK (pagina_hasta >= pagina_desde),
            PRIMARY KEY (alumno, tarea, libro, pagina_desde),
            FOREIGN KEY (alumno, tarea) REFERENCES tareas(alumno, titulo)
        );
        CREATE TABLE IF NOT EXISTS temas_evaluados (
            alumno TEXT, corte TEXT, materia TEXT, actividad TEXT, tema TEXT NOT NULL,
            libro TEXT REFERENCES libros(id), pagina_desde INTEGER, pagina_hasta INTEGER,
            PRIMARY KEY (alumno, corte, materia, actividad),
            FOREIGN KEY (alumno, corte, materia, actividad) REFERENCES notas(alumno, corte, materia, actividad)
        );
    """)
    with db:
        db.executemany("INSERT OR IGNORE INTO libros VALUES (?, ?, ?)", LIBROS)
        db.executemany("INSERT OR IGNORE INTO libros_por_materia VALUES (?, ?, ?)", [
            (alumno, materia, libro) for alumno in ("EST-A", "EST-B")
            for materia, libro in LIBRO_POR_MATERIA
            if db.execute("SELECT 1 FROM alumnos WHERE id=?", (alumno,)).fetchone()
        ])
        db.executemany("""INSERT OR IGNORE INTO lecturas_tarea
            SELECT ?, ?, ?, ?, ? WHERE EXISTS (
                SELECT 1 FROM tareas WHERE alumno=? AND titulo=?
            )""", [(*lectura, *lectura[:2]) for lectura in LECTURAS])
        db.executemany("""INSERT OR IGNORE INTO temas_evaluados
            SELECT alumno, corte, materia, actividad, ?, ?, ?, ? FROM notas
            WHERE corte='Corte de noviembre' AND materia=? AND actividad=?""",
            [(*tema[2:], *tema[:2]) for tema in TEMAS])


def normalizar(texto):
    return "".join(c for c in unicodedata.normalize("NFD", texto.lower())
                   if not unicodedata.combining(c))


def materia_solicitada(pregunta):
    aliases = (
        ("Matemáticas", r"\bmatematicas?\b"),
        ("Lengua", r"\b(?:lengua|lenguaje|literatura)\b"),
        ("Ciencias", r"\bciencias?\b"),
    )
    coincidencias = [nombre for nombre, patron in aliases if re.search(patron, pregunta)]
    return coincidencias[0] if len(coincidencias) == 1 else None


def paginas(desde, hasta):
    return f"pág. {desde}" if desde == hasta else f"págs. {desde}–{hasta}"


def consultar_libros(db, alumno, materia):
    rows = db.execute("""
        SELECT a.materia, l.titulo, l.edicion FROM libros_por_materia a
        JOIN libros l ON l.id=a.libro
        WHERE a.alumno=? AND (? IS NULL OR a.materia=?) ORDER BY a.materia, l.titulo
    """, (alumno, materia, materia)).fetchall()
    if not rows:
        return "Aún no hay libros registrados para esta consulta."
    return "📚 *Libros por materia*\n" + "\n".join(
        f"• {materia}: {titulo}" + (f" ({edicion})" if edicion != "Edición de demostración" else "")
        for materia, titulo, edicion in rows
    )


def detallar_tarea(db, alumno, materia, titulo):
    rows = db.execute("""
        SELECT l.titulo, r.pagina_desde, r.pagina_hasta FROM lecturas_tarea r
        JOIN libros l ON l.id=r.libro
        WHERE r.alumno=? AND r.tarea=? ORDER BY l.titulo, r.pagina_desde
    """, (alumno, titulo)).fetchall()
    lectura = "; ".join(f"{libro}, {paginas(desde, hasta)}" for libro, desde, hasta in rows)
    return f"• {materia}: {titulo} · {lectura or 'sin páginas registradas'}"


def consultar_lecturas(db, alumno, pregunta, materia, hoy):
    manana = hoy + timedelta(days=1)
    rows = db.execute("""
        SELECT materia, titulo, asignada, revision, estado FROM tareas
        WHERE alumno=? AND asignada<=? AND (? IS NULL OR materia=?) ORDER BY revision, materia, titulo
    """, (alumno, hoy.isoformat(), materia, materia)).fetchall()
    nombre_exacto = [r for r in rows if normalizar(r[1]) in pregunta]
    palabras_clave = {"guia", "practica", "bitacora", "diagrama", "tarea", "libro",
                      "libros", "lectura", "para", "cual", "cuales", "tiene", "leer"}
    palabras = set(re.findall(r"\b[a-z]{4,}\b", pregunta)) - palabras_clave
    sugeridas = [r for r in rows if palabras & set(re.findall(r"\b[a-z]{4,}\b", normalizar(r[1])))]
    seleccion = nombre_exacto or sugeridas or [r for r in rows if r[4] == "pendiente"]
    if "hoy" in pregunta or "manana" in pregunta:
        seleccion = [
            r for r in seleccion
            if ("hoy" in pregunta and r[2] == hoy.isoformat())
            or ("manana" in pregunta and r[3] == manana.isoformat())
        ]
    if not seleccion:
        return "No hay tareas registradas para esa consulta."
    return "📖 *Lecturas para las tareas*\n" + "\n".join(
        detallar_tarea(db, alumno, r[0], r[1]) for r in seleccion
    )


def recomendar_refuerzo(db, alumno, materia, hoy):
    corte = db.execute(
        "SELECT id FROM cortes WHERE fecha<=? ORDER BY fecha DESC, id DESC LIMIT 1", (hoy.isoformat(),)
    ).fetchone()
    if not corte:
        return "Aún no hay un corte publicado para recomendar temas."
    filas = db.execute("""
        SELECT t.materia, t.tema, AVG(n.puntaje) AS promedio, COUNT(*) FROM temas_evaluados t
        JOIN notas n USING(alumno, corte, materia, actividad)
        WHERE t.alumno=? AND t.corte=? AND (? IS NULL OR t.materia=?) AND n.puntaje IS NOT NULL
        GROUP BY t.materia, t.tema ORDER BY promedio, t.materia, t.tema
    """, (alumno, corte[0], materia, materia)).fetchall()
    if not filas:
        return "Aún no hay calificaciones asociadas a temas en este corte."
    prioritarios = [fila for fila in filas if fila[2] < UMBRAL_REFUERZO]
    if prioritarios:
        lineas = [f"📚 *Temas para reforzar · {corte[0]}*"]
        sugerencias = prioritarios
    else:
        lineas = [
            "✅ *Va bien en los temas evaluados.*",
            "Si quieren repasar, pueden empezar por los temas con las notas más bajas del corte:",
        ]
        sugerencias = [fila for fila in filas if fila[2] == filas[0][2]][:2]
    for materia_tema, tema, promedio, cantidad in sugerencias:
        nota = f"{promedio:.2f}".rstrip("0").rstrip(".").replace(".", ",")
        evidencia = "1 actividad" if cantidad == 1 else f"{cantidad} actividades"
        lineas.append(f"• {materia_tema}: {tema} ({nota}/10 en {evidencia}).")
        materiales = db.execute("""
            SELECT DISTINCT l.titulo, t.pagina_desde, t.pagina_hasta FROM temas_evaluados t
            JOIN libros l ON l.id=t.libro WHERE t.alumno=? AND t.corte=? AND t.materia=? AND t.tema=?
            AND t.pagina_desde IS NOT NULL AND t.pagina_hasta IS NOT NULL
            ORDER BY l.titulo, t.pagina_desde, t.pagina_hasta
        """, (alumno, corte[0], materia_tema, tema)).fetchall()
        for libro, desde, hasta in materiales:
            lineas.append(f"  Repaso · {libro}, {paginas(desde, hasta)}.")
    return "\n".join(lineas)


def agregar_malla_de_muestra(db):
    db.execute("""
        CREATE TABLE IF NOT EXISTS temas_de_clase (
            alumno TEXT NOT NULL REFERENCES alumnos(id), materia TEXT NOT NULL,
            tema TEXT NOT NULL, publicado TEXT NOT NULL,
            PRIMARY KEY (alumno, materia, tema, publicado)
        )
    """)
    db.executemany("""
        INSERT OR IGNORE INTO temas_de_clase
        SELECT a.id, ?, ?, c.fecha FROM alumnos a
        JOIN cortes c ON c.id = 'Corte de noviembre'
        WHERE a.id = ?
    """, [
        ("Matemáticas", "Suma de fracciones con distinto denominador", "EST-A"),
        ("Lengua", "Identificación de ideas principales", "EST-A"),
        ("Ciencias", "Etapas del ciclo del agua", "EST-A"),
        ("Matemáticas", "Fracciones equivalentes", "EST-B"),
        ("Lengua", "Ideas principales y secundarias", "EST-B"),
        ("Ciencias", "Cambios de estado del agua", "EST-B"),
        ("Ciencias", "Cómo diseñar un sistema de riego con agua reutilizada", "EST-A"),
        ("Lengua", "Cómo entrevistar y verificar testimonios", "EST-A"),
        ("Ciencias", "Germinación y registro de observaciones", "EST-B"),
        ("Lengua", "Leyendas ecuatorianas y reseñas", "EST-B"),
    ])


def consultar_temas_de_clase(db, alumno, materia, hoy):
    filas = db.execute("""
        SELECT materia, tema FROM temas_de_clase
        WHERE alumno=? AND (? IS NULL OR materia=?) AND publicado<=?
        GROUP BY materia, tema ORDER BY materia, MAX(publicado) DESC, tema
    """, (alumno, materia, materia, hoy.isoformat())).fetchall()
    if not filas:
        return "El colegio todavía no ha publicado temas para esta consulta."
    return "📖 *Temas que está estudiando*\n" + "\n".join(
        f"• {materia_publicada}: {tema}" for materia_publicada, tema in filas
    )


def agregar_nombres_de_representantes(db):
    columnas = {fila[1] for fila in db.execute("PRAGMA table_info(vinculos)")}
    if "trato" not in columnas:
        db.execute("ALTER TABLE vinculos ADD COLUMN trato TEXT")
    db.executemany("UPDATE vinculos SET trato=? WHERE alumno=? AND trato IS NULL", [
        ("Abrahan", "EST-A"), ("Jandony", "EST-B"),
    ])

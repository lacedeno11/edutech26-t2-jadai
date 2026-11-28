"""Fichas profesionales para docentes asignados al alumno de la consulta."""

import re
from threading import Lock
from time import monotonic
from aprendizaje import materia_solicitada, normalizar


def agregar_fichas_de_muestra(db):
    db.execute("""
        CREATE TABLE IF NOT EXISTS fichas_docentes(
            nombre TEXT PRIMARY KEY, edad INTEGER CHECK(edad BETWEEN 18 AND 100),
            titulo TEXT NOT NULL, anios_docencia INTEGER NOT NULL CHECK(anios_docencia >= 0),
            trayectoria TEXT NOT NULL, especialidad TEXT NOT NULL
        )
    """)
    db.executemany("""
        INSERT OR IGNORE INTO fichas_docentes
        SELECT ?, ?, ?, ?, ?, ?
        WHERE EXISTS (SELECT 1 FROM docentes WHERE nombre = ?)
    """, [(*ficha, ficha[0]) for ficha in [
        (
            'Diego Paredes', 36, 'Licenciatura en Educación con mención en Lengua y Literatura', 9,
            'Ha enseñado en básica superior y bachillerato. Antes coordinó el club de lectura del Colegio Horizonte.',
            'Comprensión lectora, escritura y expresión oral',
        ),
        (
            'Ana Ríos', 39, 'Licenciatura en Educación Matemática', 12,
            'Ha enseñado Matemáticas en básica superior y dirigió talleres de resolución de problemas en el Colegio Sendero.',
            'Razonamiento matemático y resolución de problemas',
        ),
        (
            'Valeria Mendoza', 34, 'Licenciatura en Educación con mención en Ciencias Naturales', 8,
            'Ha enseñado en básica superior y coordinó actividades de laboratorio en el Colegio Nueva Alameda.',
            'Aprendizaje experimental y proyectos de ciencias',
        ),
    ]])


def consultar_docentes(db, alumno, nombre_alumno, pregunta, materia):
    busca_docente = re.search(r"\b(?:profesores?|profesoras?|profes?|docentes?)\b", pregunta)
    busca_perfil = re.search(
        r"\b(?:quien es|quienes son|quien ensena|quien le da|donde estudio|de donde viene|"
        r"formacion|titulos?|trayectoria|edad|experiencia|perfiles?|fichas?)\b",
        pregunta,
    )
    busca_horario = 'horario' in pregunta or 'cuando atiende' in pregunta
    if not (busca_docente or busca_perfil or busca_horario):
        return None

    asignados = db.execute("""
        SELECT d.nombre, d.materia, d.atencion, f.edad, f.titulo,
               f.anios_docencia, f.trayectoria, f.especialidad
        FROM docentes d LEFT JOIN fichas_docentes f ON d.nombre=f.nombre
        WHERE d.alumno=? ORDER BY d.materia
    """, (alumno,)).fetchall()
    mencionados = []
    for ficha in asignados:
        nombre = normalizar(ficha[0])
        if re.search(r"\b" + re.escape(nombre) + r"\b", pregunta):
            mencionados.append(ficha)
    if not mencionados and busca_docente and busca_perfil:
        mencionados = [
            ficha for ficha in asignados
            if re.search(r"\b" + re.escape(normalizar(ficha[0].split()[-1])) + r"\b", pregunta)
        ]

    candidatos = mencionados or [f for f in asignados if materia is None or f[1] == materia]
    if not candidatos:
        return 'Coordinación puede confirmar quién da esa materia y su horario de atención.'
    busca_equipo = bool(busca_docente and re.search(
        r"\b(?:todos|todas|quienes son|fichas|perfiles)\b", pregunta
    ))
    if busca_perfil and not mencionados and materia is None and not busca_equipo:
        return '¿De qué docente quieres saber? Puedes decirme su nombre o la materia que enseña.'

    if busca_equipo and len(candidatos) > 1:
        return f'👩‍🏫 *Docentes de {nombre_alumno}*\n\n' + '\n'.join(
            f'• {asignatura}: *{docente}*' + (f' · {titulo}, {anios} años de docencia.' if titulo else '.')
            for docente, asignatura, _, _, titulo, anios, *_ in candidatos
        )

    if len(candidatos) != 1 or (busca_horario and not busca_perfil):
        return f'👩‍🏫 *Docentes de {nombre_alumno}*\n' + '\n'.join(
            f'• {docente} enseña {asignatura}. Atención: {atencion}.'
            for docente, asignatura, atencion, *_ in candidatos
        )

    docente, asignatura, atencion, edad, titulo, anios, trayectoria, especialidad = candidatos[0]
    lineas = [f'👨‍🏫 *{docente}*', f'Le enseña {asignatura} a {nombre_alumno}.']
    if titulo:
        lineas.extend([
            f'🎓 *Formación* · {titulo}.',
            f'📚 *Trayectoria* · {anios} años de docencia. {trayectoria}',
            f'✍️ *Especialidad* · {especialidad}.',
        ])
        if edad is not None:
            lineas.append(f'• Edad: {edad} años.')
    else:
        lineas.append('Su ficha de formación y trayectoria aún está pendiente de publicación.')
    lineas.append(f'📅 *Atención a familias* · {atencion}.')
    return '\n\n'.join(lineas)

# Solo se publican los perfiles profesionales ficticios del directorio de la demo.
PERFILES = {
    "Ana Ríos": "ana-rios",
    "Diego Paredes": "diego-paredes",
    "Valeria Mendoza": "valeria-mendoza",
}
REPO = "lacedeno11/edutech26-t2-jadai"


_pendientes = {}
_lock = Lock()


def materia_pendiente(clave, pregunta):
    """Solo la siguiente respuesta breve del mismo chat puede completar la ficha."""
    with _lock:
        hasta = _pendientes.pop(clave, 0)
    return (hasta > monotonic() and len(pregunta.split()) <= 4
            and materia_solicitada(pregunta) is not None)


def pedir_materia(clave):
    with _lock:
        ahora = monotonic()
        for k in list(_pendientes):
            if _pendientes[k] <= ahora:
                del _pendientes[k]
        if len(_pendientes) >= 256:
            del _pendientes[next(iter(_pendientes))]
        _pendientes[clave] = ahora + 180


def perfil_para_whatsapp(db, alumno, pregunta):
    """Devuelve una ficha individual, una aclaración, o None para el flujo habitual."""
    asignados = db.execute("SELECT nombre, materia FROM docentes WHERE alumno=? ORDER BY materia",
                           (alumno,)).fetchall()
    palabras = set(re.findall(r"\w+", pregunta))
    mencionados = [(n, m) for n, m in asignados if palabras.intersection(normalizar(n).split())]
    pide_docente = re.search(
        r"\b(profe(?:sor(?:a|es|as)?|s)?|maestr[oa]s?|docentes?|quien (?:le )?(?:ensena|da)|"
        r"quien dicta|perfil profesional|ficha docente)\b", pregunta)
    if not mencionados and not pide_docente:
        return None
    materia = materia_solicitada(pregunta)
    candidatos = [(n, m) for n, m in (mencionados or asignados) if not materia or m == materia]
    if len(candidatos) != 1:
        if not mencionados and palabras.intersection({"todos", "todas", "quienes", "profesores", "docentes"}):
            return {"texto": consultar_docentes(db, alumno, "tu familia", "quienes son todos sus profesores", None)}
        opciones = ", ".join(m for _, m in asignados)
        return {"aclarar": bool(asignados), "texto": f"¿De qué docente quieres la ficha? Puedes decirme el nombre o la materia: {opciones}."}
    nombre, materia = candidatos[0]
    ficha = consultar_docentes(db, alumno, "tu estudiante", "quien es " + normalizar(nombre), materia)
    slug = PERFILES.get(nombre)
    if not ficha or not slug:
        return {"texto": ficha or "Coordinación puede confirmar la ficha de ese docente."}
    return {"docente": nombre, "materia": materia, "ficha": ficha,
            "perfil": f"https://github.com/{REPO}/blob/main/data/docentes/{slug}.md",
            "imagen": f"https://raw.githubusercontent.com/{REPO}/main/data/docentes/{slug}.jpg"}

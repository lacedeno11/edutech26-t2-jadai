"""Promedios simples de actividades calificadas y conducta publicada del corte."""
def conducta_de_muestra(db):
    db.execute("""CREATE TABLE IF NOT EXISTS conducta (
        alumno TEXT NOT NULL REFERENCES alumnos(id),
        corte TEXT NOT NULL REFERENCES cortes(id),
        valoracion TEXT NOT NULL,
        PRIMARY KEY(alumno, corte))""")
    db.executemany("INSERT OR IGNORE INTO conducta VALUES(?, ?, ?)", [
        ("EST-A", "Corte de noviembre", "A"), ("EST-B", "Corte de noviembre", "B")
    ])

def resumen(db, alumno, corte, solo_conducta=False):
    conducta = db.execute("SELECT valoracion FROM conducta WHERE alumno=? AND corte=?",
                          (alumno, corte)).fetchone()
    lineas = []
    if not solo_conducta:
        promedios = db.execute("""SELECT materia, round(avg(puntaje), 2) FROM notas
            WHERE alumno=? AND corte=? AND puntaje IS NOT NULL GROUP BY materia
            ORDER BY CASE materia WHEN 'Matemáticas' THEN 1 WHEN 'Lengua' THEN 2 ELSE 3 END, materia""",
            (alumno, corte)).fetchall()
        for materia, promedio in promedios:
            nota = f"{promedio:g}".replace(".", ",")
            lineas.append(f"{materia}: {nota}/10")
        if not promedios:
            lineas.append("Sin notas publicadas en este corte.")
    lineas.append("Conducta: " + (conducta[0] if conducta else "sin valoración registrada"))
    return "\n".join(lineas)

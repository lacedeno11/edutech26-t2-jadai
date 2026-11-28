"""Agenda de atención de la demo. SQLite independiente del expediente escolar."""
from contextlib import closing
from datetime import datetime, time, timedelta
import json
import os
import re
import sqlite3
from zoneinfo import ZoneInfo

from aprendizaje import normalizar, materia_solicitada

ZONA = ZoneInfo("America/Guayaquil")
DIAS = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")
PEDIR = re.compile(r"\b(?:citas?|agendar|reservar|reunion|turno|reunirme)\b")


def conectar():
    db = sqlite3.connect(os.getenv("AULA_AGENDA_DB", "/agenda/citas.sqlite"), timeout=2)
    db.row_factory = sqlite3.Row
    db.executescript("""
        CREATE TABLE IF NOT EXISTS dialogos(
            canal TEXT, familia TEXT, alumno TEXT, docente TEXT, fase TEXT,
            opciones TEXT, vence REAL, PRIMARY KEY(canal,familia,alumno));
        CREATE TABLE IF NOT EXISTS citas(
            canal TEXT, docente TEXT, inicio TEXT, familia TEXT, alumno TEXT,
            PRIMARY KEY(canal,docente,inicio));
    """)
    return db


def guardar(db, clave, docente, fase, opciones, ahora):
    db.execute("INSERT OR REPLACE INTO dialogos VALUES(?,?,?,?,?,?,?)",
               (*clave, docente, fase, json.dumps(opciones), ahora.timestamp()+1800))


def recordar(clave, docente, ahora):
    with closing(conectar()) as db, db:
        guardar(db, clave, docente, "perfil", [], ahora)


def mostrar(inicio):
    d = datetime.fromisoformat(inicio)
    return f"{DIAS[d.weekday()]} {d:%d/%m} a las {d:%H:%M}"


def horarios(db, canal, docente, atencion, ahora):
    franja = re.search(r"(\w+), de (\d\d:\d\d) a (\d\d:\d\d)", atencion)
    if not franja or franja[1] not in DIAS:
        return []
    libres = []
    for delta in range(15):
        dia = ahora.date() + timedelta(days=delta)
        if DIAS[dia.weekday()] != franja[1]:
            continue
        cursor = datetime.combine(dia, time.fromisoformat(franja[2]), ZONA)
        fin = datetime.combine(dia, time.fromisoformat(franja[3]), ZONA)
        while cursor + timedelta(minutes=15) <= fin:
            inicio = cursor.isoformat(timespec="minutes")
            if cursor > ahora and not db.execute(
                "SELECT 1 FROM citas WHERE canal=? AND docente=? AND inicio=?",
                (canal, docente, inicio)).fetchone():
                libres.append(inicio)
                if len(libres) == 3:
                    return libres
            cursor += timedelta(minutes=15)
    return libres


def citas_activas(db, clave, ahora):
    return db.execute("SELECT docente,inicio FROM citas WHERE canal=? AND familia=? AND alumno=? "
                      "AND inicio>? ORDER BY inicio", (*clave, ahora.isoformat(timespec="minutes"))).fetchall()


def atender(escolar, clave, q, ahora):
    """Solo recibe familias verificadas. La selección y la reserva se serializan."""
    pide = bool(PEDIR.search(q))
    with closing(conectar()) as db, db:
        db.execute("BEGIN IMMEDIATE")
        sesion = db.execute("SELECT * FROM dialogos WHERE canal=? AND familia=? AND alumno=? AND vence>?",
                            (*clave, ahora.timestamp())).fetchone()
        fase = sesion["fase"] if sesion else ""
        q = q.strip(" ¡!¿?.")
        if re.search(r"\b(mis citas|que citas tengo|cuando es mi cita)\b", q):
            citas = citas_activas(db, clave, ahora)
            return ("Tus citas en la agenda de demostración:\n" + "\n".join(
                f"• {c['docente']} · {mostrar(c['inicio'])}" for c in citas)
                if citas else "Aún no tienes citas reservadas en la agenda de demostración.")
        if fase in ("docente", "elegir", "confirmar") and q in ("no", "cancelar", "mejor no"):
            guardar(db, clave, sesion["docente"], "perfil", [], ahora)
            return "Solicitud descartada."
        docentes = escolar.execute("SELECT nombre,materia,atencion FROM docentes WHERE alumno=? ORDER BY materia",
                                   (clave[2],)).fetchall()
        palabras = set(re.findall(r"\w+", q))
        materia = materia_solicitada(q)
        elegidos = [d for d in docentes if palabras.intersection(normalizar(d[0]).split()) or d[1] == materia]
        confirma = q in ("si", "si confirmo", "confirmo", "confirmar")
        opcion = re.fullmatch(r"(?:la |opcion )?([1-3])", q)
        if not (pide or (fase == "docente" and elegidos) or
                (fase in ("elegir", "confirmar") and (confirma or opcion))):
            return None
        if re.search(r"\bno (?:quiero|deseo|puedo) (?:una |la )?(?:cita|reservar|agendar)", q):
            return "Entendido."
        if re.search(r"\b(cancelar|anular|cambiar|reprogramar)\b", q):
            return "Para cambiar o cancelar una cita ya reservada, contacta a coordinación."
        nombre = elegidos[0][0] if len(elegidos) == 1 else None
        # Usar el docente anterior solo en peticiones genéricas, nunca ante otro nombre.
        if not elegidos and sesion and (" con " not in f" {q} " or q.endswith((" con ella", " con el"))):
            nombre = sesion["docente"]
        docente = next((d for d in docentes if d[0] == nombre), None)
        if not docente:
            guardar(db, clave, "", "docente", [], ahora)
            return "¿Con qué docente quieres la cita? " + " · ".join(f"{n} ({m})" for n,m,_ in docentes)
        existente = next((c for c in citas_activas(db, clave, ahora) if c["docente"] == nombre), None)
        if existente:
            return f"Ya tienes una cita en la agenda de demostración con {nombre}: {mostrar(existente['inicio'])} (hora de Ecuador)."
        if sesion and sesion["docente"] == nombre and (opcion or confirma):
            opciones = json.loads(sesion["opciones"])
            if opcion and fase == "elegir" and int(opcion[1]) <= len(opciones):
                inicio = opciones[int(opcion[1])-1]
                guardar(db, clave, nombre, "confirmar", [inicio], ahora)
                return f"¿Confirmas tu cita de demostración con {nombre} el {mostrar(inicio)}, hora de Ecuador? Responde CONFIRMO o CANCELAR."
            if confirma and fase == "confirmar":
                inicio = opciones[0]
                if datetime.fromisoformat(inicio) > ahora:
                    guardada = db.execute("INSERT OR IGNORE INTO citas VALUES(?,?,?,?,?)",
                                          (clave[0], nombre, inicio, clave[1], clave[2])).rowcount
                    if guardada:
                        guardar(db, clave, nombre, "perfil", [], ahora)
                        return f"✅ Cita confirmada en la agenda de demostración con {nombre}: {mostrar(inicio)} (hora de Ecuador). Duración: 15 minutos."
        opciones = horarios(db, clave[0], nombre, docente[2], ahora)
        guardar(db, clave, nombre, "elegir", opciones, ahora)
        if not opciones:
            return f"No hay horarios disponibles con {nombre} en las próximas dos semanas. Consulta con coordinación."
        return (f"Agenda de demostración · {nombre}\nHorarios de 15 minutos (Ecuador):\n"
                + "\n".join(f"{i}. {mostrar(h)}" for i,h in enumerate(opciones,1))
                + "\nResponde con el número del horario que prefieres.")

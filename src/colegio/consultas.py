"""API interna de la demo. Resuelve el vínculo en cada lectura y usa datos sintéticos."""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import json, os, re, sqlite3, hmac
from inicializar import firmar
from boletin import resumen
from docentes import consultar_docentes, perfil_para_whatsapp, materia_pendiente, pedir_materia
from aprendizaje import (
    consultar_lecturas, consultar_libros, detallar_tarea, materia_solicitada,
    consultar_temas_de_clase, normalizar, recomendar_refuerzo,
)
from contextlib import closing
import agenda
import luna

ZONA=ZoneInfo('America/Guayaquil')
def dia_corto(d): return d.strftime('%d/%m')
def menu(representante, alumno):
    saludo = f"¡Hola, {representante}!" if representante else "¡Hola!"
    return (
        f"👋 {saludo} ¿En qué te puedo ayudar con {alumno}?\n\n"
        "📊 Consultar sus notas y conducta\n"
        "📝 Ver tareas y páginas para leer\n"
        "📅 Revisar su asistencia\n"
        "📖 Ver qué temas está estudiando\n"
        "📚 Saber qué temas necesita reforzar\n"
        "👩‍🏫 Conocer a sus docentes\n\n"
        "Puedes escribirme o mandarme una nota de voz 🎙️"
    )


# Consultas de solo lectura disponibles para contextualizar la respuesta.
FUENTES = ("notas", "promedio", "asistencia hoy", "asistencia ayer",
           "tareas hoy", "tareas manana", "paginas", "libros", "temas en clase",
           "temas para reforzar", "quienes son todos sus profesores", "resumen de la semana")


def respuesta(db,id,nombre,q,hoy,representante=None, *, whatsapp=False, salida=None):
    pregunta = q
    q=normalizar(q)
    otro=db.execute('SELECT nombre FROM alumnos WHERE id<>?',(id,)).fetchall()
    if any(re.search(r'\b'+re.escape(normalizar(r[0]))+r'\b',q) for r in otro):
        return 'Solo puedes consultar los registros de tu familia.'
    if re.fullmatch(r"(?:hola|buenos dias|buenas tardes|buenas noches|buenas|menu)(?:[,!¡. ]*hola)?[!¡?. ]*", q.strip(" ¡!¿?")):
        return menu(representante, nombre)
    if whatsapp and pregunta.strip() and len(pregunta) <= 2000:
        chat = (salida["telefonoColegio"], firmar(salida["destinatario"])) if salida else None
        ahora = datetime.now(ZONA)
        clave_agenda = (*chat, id) if chat else None
        if clave_agenda:
            try:
                cita = agenda.atender(db, clave_agenda, q, ahora)
            except sqlite3.Error:
                cita = ("La agenda está temporalmente fuera de servicio. Vuelve a intentarlo."
                        if agenda.PEDIR.search(q) or q.strip() in ("1", "2", "3", "confirmo") else None)
            if cita:
                return cita
        consulta_docente = "profe de " + q if chat and materia_pendiente(chat, q) else q
        perfil = perfil_para_whatsapp(db, id, consulta_docente)
        if perfil:
            if perfil.get("aclarar") and chat:
                pedir_materia(chat)
            if "texto" in perfil:
                return perfil["texto"]
            if clave_agenda:
                try:
                    agenda.recordar(clave_agenda, perfil["docente"], ahora)
                except sqlite3.Error:
                    pass
            pide_redes = re.search(r"\b(redes|instagram|linkedin|facebook|huella|portafolio)\b", q)
            if pide_redes:
                descripcion = "El colegio publica su trayectoria y proyectos en la ficha profesional de la demo. No hay redes personales verificadas en el directorio."
            else:
                descripcion = luna.responder(consulta_docente, hoy, {"ficha profesional": perfil["ficha"]})
                if not descripcion:
                    descripcion = perfil["ficha"]
            if salida is not None:
                salida["imagenDocente"] = perfil["imagen"]
            return (f'*{perfil["docente"]} · {perfil["materia"]}*\n'
                    f'{descripcion[:650]}\n\nPerfil profesional: {perfil["perfil"]}\n'
                    'Docente ficticio · retrato ilustrado.\nPara ver horarios disponibles escribe «quiero una cita». ')
        registros = {tema: resolver(db, id, "El estudiante", tema, hoy) for tema in FUENTES}
        # Eliminar el nombre del alumno de la pregunta antes de enviarla al modelo.
        pregunta_modelo = re.sub(r"\b" + re.escape(normalizar(nombre)) + r"\b",
                                 "el estudiante", normalizar(pregunta))
        texto = luna.responder(pregunta_modelo, hoy, registros)
        if texto:
            return texto
    return resolver(db, id, nombre, q, hoy)


def resolver(db, id, nombre, q, hoy):
    materia = materia_solicitada(q)
    pide_paginas = bool(re.search(r"\b(paginas?|pags?|capitulos?)\b", q))
    pide_libros = bool(re.search(r"\b(libros?|textos? escolares)\b", q))
    pide_tarea = bool(re.search(r"\b(tareas?|deberes?|guia|bitacora|diagrama|practica)\b", q))
    pide_lecturas = pide_paginas or (pide_libros and pide_tarea) or bool(re.search(r"\b(?:que (?:tiene que |debe )?leer|lecturas (?:para|de))\b", q))
    pide_catalogo = pide_libros and (not pide_lecturas or bool(re.search(r"\b(usan?|utilizan?|por materia|cada materia)\b", q)))
    pide_refuerzo = bool(re.search(r"\b(reforz\w*|repas\w*|mejor\w*|practic\w*)\b", q)) and (
        bool(re.search(r"\b(temas?|notas?|calificaciones?|materia|repas\w*|reforz\w*)\b", q)) or materia is not None
    )
    pide_refuerzo = pide_refuerzo or ("tema" in q and "ayud" in q)
    pregunta_por_clases = bool(re.search(
        r"\b(?:estudia|estudiando|aprende|aprendiendo|viendo|en clase)\b", q
    ))
    menciona_temas = bool(re.search(r"\b(?:temas?|contenidos?|malla)\b", q))
    pide_temas_de_clase = (menciona_temas or (pregunta_por_clases and "que" in q.split())) and (
        not pide_refuerzo or pregunta_por_clases
    )
    material = []
    if pide_temas_de_clase:
        material.append(consultar_temas_de_clase(db, id, materia, hoy))
    if pide_catalogo:
        material.append(consultar_libros(db, id, materia))
    if pide_lecturas:
        material.append(consultar_lecturas(db, id, q, materia, hoy))
    if pide_refuerzo:
        material.append(recomendar_refuerzo(db, id, materia, hoy))
    if material:
        return nombre + "\n\n" + "\n\n".join(material)

    quiere_promedio = 'promedio' in q or 'media por materia' in q
    quiere_conducta = 'conducta' in q or 'comportamiento' in q
    quiere_notas = bool(re.search(r'\b(notas?|calificaciones?|corte|boleta)\b', q))
    if quiere_promedio or quiere_conducta or quiere_notas:
        corte=db.execute('SELECT id,fecha FROM cortes WHERE fecha<=? ORDER BY fecha DESC LIMIT 1',(hoy.isoformat(),)).fetchone()
        if not corte:return 'Aún no hay un corte publicado.'
        encabezado = f'{nombre} · {corte[0]}'
        if quiere_promedio or quiere_conducta:
            solo_conducta = quiere_conducta and not (quiere_promedio or quiere_notas)
            return encabezado+'\n'+resumen(db,id,corte[0],solo_conducta)
        rows=db.execute('SELECT materia,actividad,puntaje FROM notas WHERE alumno=? AND corte=? ORDER BY materia,actividad',(id,corte[0])).fetchall()
        return f'{nombre} · {corte[0]} · {corte[1]}\n' + ('\n'.join(f'{m} · {a}: {p:g}/10' for m,a,p in rows) if rows else 'Sin notas publicadas al corte.')
    ficha_docente = consultar_docentes(db, id, nombre, q, materia)
    if ficha_docente is not None:
        return ficha_docente
    if any(x in q for x in ('asist','falto','falta','ausen','vino','fue a clase')):
        dia=hoy-timedelta(days=1) if 'ayer' in q else hoy
        rows=db.execute('SELECT hora,materia,estado,motivo FROM asistencia WHERE alumno=? AND dia=? ORDER BY hora',(id,dia.isoformat())).fetchall()
        if not rows:return f'{nombre} · {dia_corto(dia)}: sin registro de asistencia.'
        return f'📅 {nombre} · Asistencia {dia_corto(dia)}\n'+'\n'.join(f'{h} · {m}: {e}.' + (' Motivo: '+(motivo or 'Inspectoría aún no ha registrado el motivo.') if e=='ausente' else '') for h,m,e,motivo in rows)
    if 'tarea' in q or 'revisa' in q or 'dejaron' in q or 'deber' in q or 'entrega' in q:
        manana=hoy+timedelta(days=1);bloques=[]
        if 'hoy' in q or 'manana' not in q:
            rows=db.execute('SELECT materia,titulo FROM tareas WHERE alumno=? AND asignada=? ORDER BY materia,titulo',(id,hoy.isoformat())).fetchall()
            bloques.append(f'📝 Asignadas hoy ({dia_corto(hoy)})\n'+('\n'.join(detallar_tarea(db,id,m,t) for m,t in rows) or 'Sin tareas registradas.'))
        if 'manana' in q:
            rows=db.execute('SELECT materia,titulo FROM tareas WHERE alumno=? AND revision=? ORDER BY materia,titulo',(id,manana.isoformat())).fetchall()
            bloques.append(f'📅 Se revisan mañana ({dia_corto(manana)})\n'+('\n'.join(detallar_tarea(db,id,m,t) for m,t in rows) or 'Sin revisiones registradas.'))
        return nombre+'\n'+'\n\n'.join(bloques)
    if any(x in q for x in ('ayud','actividad','fracciones')):
        tarea=db.execute("SELECT titulo FROM tareas WHERE alumno=? AND estado='pendiente' ORDER BY revision, materia DESC LIMIT 1",(id,)).fetchone()
        return (f'La actividad pendiente es «{tarea[0]}». ' if tarea else 'No hay tareas pendientes registradas. ')+'¿Quieres consultar el horario de atención de su profesora?'
    if 'semana' in q or 'como va' in q:
        lunes=hoy-timedelta(days=hoy.weekday())
        asistencia=db.execute("SELECT count(*),count(CASE WHEN estado='ausente' THEN 1 END) FROM asistencia WHERE alumno=? AND dia BETWEEN ? AND ?",(id,lunes.isoformat(),hoy.isoformat())).fetchone()
        pendientes=db.execute("SELECT materia FROM tareas WHERE alumno=? AND asignada<=? AND estado='pendiente' ORDER BY materia",(id,hoy.isoformat())).fetchall()
        logro=db.execute('SELECT observacion FROM seguimiento WHERE alumno=? AND dia BETWEEN ? AND ? ORDER BY dia DESC LIMIT 1',(id,lunes.isoformat(),hoy.isoformat())).fetchone()
        inicio='Asistió toda la semana.' if asistencia[0] and not asistencia[1] else (f'{nombre} registra {asistencia[1]} falta(s) esta semana.' if asistencia[0] else 'Aún no hay asistencia registrada esta semana.')
        tareas=f'Tiene una tarea pendiente de {pendientes[0][0]}' if len(pendientes)==1 else f'Tiene {len(pendientes)} tareas pendientes'
        lineas = [f"📋 *{nombre} · Resumen de la semana*",
                  ("✅ " if asistencia[0] and not asistencia[1] else "📅 ") + inicio,
                  f"📝 {tareas}."]
        if logro:
            lineas.append("⭐ " + logro[0][:1].upper() + logro[0][1:] + ".")
        if pendientes:
            lineas.append("¿Quieres que te diga qué páginas tiene que leer?")
        return "\n\n".join(lineas)
    return f'Puedes consultar por {nombre}: notas al corte, tareas de hoy, revisiones de mañana, asistencia, libros por materia, páginas por tarea, temas que está estudiando, temas para reforzar u horario de su profesora.'

class API(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def do_POST(self):
        if self.path not in ('/escolar/consulta','/escolar/vinculo','/escolar/demo'):return self.send_error(404)
        if not hmac.compare_digest(self.headers.get('Authorization',''),'Bearer '+os.environ['ASR_BEARER']):return self.send_error(401)
        try:
            size=int(self.headers.get('Content-Length',0))
            if not 0<size<=16000:return self.send_error(413)
            data=json.loads(self.rfile.read(size))
            if self.path == '/escolar/demo':
                alumno = {'jaime': 'EST-A', 'martin': 'EST-B'}.get(data.get('perfil'))
                pregunta = data.get('pregunta', '')
                if not alumno or not isinstance(pregunta, str) or len(pregunta) > 2000:
                    return self.send_error(400)
                with closing(sqlite3.connect('file:/db/escuela.sqlite?mode=ro', uri=True)) as db:
                    row = db.execute('SELECT nombre FROM alumnos WHERE id=?', (alumno,)).fetchone()
                    if not row:
                        return self.send_error(404)
                    sesion = data.get('sesion', '')
                    if not isinstance(sesion, str) or not re.fullmatch(r'[a-zA-Z0-9-]{1,80}', sesion):
                        sesion = None
                    contexto = {'telefonoColegio': 'demo-web', 'destinatario': sesion} if sesion else None
                    texto = respuesta(db, alumno, row[0], pregunta, datetime.now(ZONA).date(),
                                      whatsapp=True, salida=contexto)
                    result = {'texto': texto}
                    if contexto and contexto.get('imagenDocente'):
                        result['imagenDocente'] = contexto['imagenDocente']
                body = json.dumps(result, ensure_ascii=False).encode()
                self.send_response(200)
                self.send_header('Content-Type', 'application/json')
                self.send_header('Content-Length', str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            num=data['destinatario']; canal=data['telefonoColegio']; q=data.get('pregunta','')
            if not all(isinstance(n,str) and n.isdigit() and len(n)<=24 for n in (num,canal)) or not isinstance(q,str):return self.send_error(400)
            with closing(sqlite3.connect('file:/db/escuela.sqlite?mode=ro',uri=True)) as db:
                row=db.execute('SELECT a.id,a.nombre,v.trato FROM vinculos v JOIN alumnos a ON a.id=v.alumno WHERE v.canal=? AND v.tel_hash=?',(canal,firmar(num))).fetchone()
                result={'telefonoColegio':canal,'destinatario':num,'autorizado':bool(row)}
                if self.path.endswith('/vinculo'):
                    result['mediaId']=data.get('mediaId') if row else None
                else: result['texto']=respuesta(db,row[0],row[1],q,datetime.now(ZONA).date(),row[2],whatsapp=True,salida=result) if row else 'Este número no está vinculado. Consulta con el colegio para activar el acceso.'
        except (KeyError,TypeError,ValueError):return self.send_error(400)
        body=json.dumps(result,ensure_ascii=False).encode();self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
if __name__=='__main__':ThreadingHTTPServer(('0.0.0.0',5695),API).serve_forever()

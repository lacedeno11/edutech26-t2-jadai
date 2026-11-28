"""Carga de la escuela ficticia del hackathon. Los teléfonos solo entran por stdin."""
import sys, os, json, hmac, hashlib, sqlite3
from datetime import date, timedelta
from boletin import conducta_de_muestra
from docentes import agregar_fichas_de_muestra
from aprendizaje import agregar_malla_de_muestra, agregar_material_de_muestra, agregar_nombres_de_representantes

def firmar(s):
    return hmac.new(os.environ['ASR_BEARER'].encode(), s.encode(), hashlib.sha256).hexdigest()

def inicializar(db, fecha, numeros, canal):
    db.executescript("""
    PRAGMA foreign_keys=ON;
    CREATE TABLE IF NOT EXISTS alumnos(id TEXT PRIMARY KEY, nombre TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS vinculos(canal TEXT, tel_hash TEXT, alumno TEXT REFERENCES alumnos, PRIMARY KEY(canal,tel_hash));
    CREATE TABLE IF NOT EXISTS cortes(id TEXT PRIMARY KEY, fecha TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS notas(alumno TEXT REFERENCES alumnos,corte TEXT REFERENCES cortes,materia TEXT,actividad TEXT,puntaje REAL CHECK(puntaje BETWEEN 0 AND 10), PRIMARY KEY(alumno,corte,materia,actividad));
    CREATE TABLE IF NOT EXISTS tareas(alumno TEXT REFERENCES alumnos,titulo TEXT,materia TEXT,asignada TEXT,revision TEXT,estado TEXT, PRIMARY KEY(alumno,titulo));
    CREATE TABLE IF NOT EXISTS asistencia(alumno TEXT REFERENCES alumnos,dia TEXT,hora TEXT,materia TEXT,estado TEXT,motivo TEXT, PRIMARY KEY(alumno,dia,hora));
    CREATE TABLE IF NOT EXISTS seguimiento(alumno TEXT REFERENCES alumnos, dia TEXT, observacion TEXT, PRIMARY KEY(alumno,dia));
    CREATE TABLE IF NOT EXISTS docentes(alumno TEXT REFERENCES alumnos,materia TEXT,nombre TEXT,atencion TEXT, PRIMARY KEY(alumno,materia));
    """)
    hoy=fecha.isoformat(); manana=(fecha+timedelta(days=1)).isoformat(); ayer=(fecha-timedelta(days=1)).isoformat()
    with db:
        db.executemany('INSERT OR REPLACE INTO alumnos VALUES(?,?)',[('EST-A','Jaime'),('EST-B','Martín')])
        db.execute('INSERT OR REPLACE INTO cortes VALUES(?,?)',('Corte de noviembre',hoy))
        conducta_de_muestra(db)
        for alumno,numero in numeros.items():
            assert numero.isdigit() and 8<=len(numero)<=15
            db.execute('INSERT INTO vinculos (canal, tel_hash, alumno) VALUES(?,?,?) ON CONFLICT(canal, tel_hash) DO UPDATE SET alumno=excluded.alumno',(canal,firmar(numero),alumno))
        for alumno,scores in [('EST-A',[7,8,9,8,9,10]),('EST-B',[8,9,10,10,8,9])]:
            for (materia,actividad),nota in zip([('Matemáticas','Fracciones'),('Matemáticas','Problemas'),('Ciencias','Laboratorio'),('Ciencias','Proyecto'),('Lengua','Lectura'),('Lengua','Exposición')],scores):
                db.execute('INSERT OR REPLACE INTO notas VALUES(?,?,?,?,?)',(alumno,'Corte de noviembre',materia,actividad,nota))
        db.executemany('INSERT OR REPLACE INTO tareas VALUES(?,?,?,?,?,?)',[
          ('EST-A','Guía de fracciones','Matemáticas',hoy,manana,'pendiente'),
          ('EST-A','Bitácora de lectura','Lengua',hoy,(fecha+timedelta(days=3)).isoformat(),'pendiente'),
          ('EST-A','Diagrama del ciclo del agua','Ciencias',ayer,manana,'pendiente'),
          ('EST-B','Práctica de fracciones','Matemáticas',hoy,manana,'pendiente'),
          ('EST-A','Entrevista sobre el cuidado del agua','Lengua',hoy,(fecha+timedelta(days=2)).isoformat(),'pendiente'),
          ('EST-B','Registro de semillas germinadas','Ciencias',hoy,(fecha+timedelta(days=2)).isoformat(),'pendiente'),
          ('EST-B','Reseña de una leyenda ecuatoriana','Lengua',hoy,(fecha+timedelta(days=3)).isoformat(),'pendiente')])
        lunes=fecha-timedelta(days=fecha.weekday())
        for alumno in ('EST-A','EST-B'):
            for offset in range(fecha.weekday()+1):
                dia=(lunes+timedelta(days=offset)).isoformat()
                for hora,materia in [('08:00','Matemáticas'),('10:00','Ciencias')]:
                    falta=alumno=='EST-A' and dia==hoy and hora=='08:00'
                    db.execute('INSERT OR REPLACE INTO asistencia VALUES(?,?,?,?,?,?)',(alumno,dia,hora,materia,'ausente' if falta else 'presente','Permiso familiar registrado por Inspectoría.' if falta else None))
        db.executemany('INSERT OR REPLACE INTO docentes VALUES(?,?,?,?)',[(i,'Matemáticas','Ana Ríos','miércoles, de 15:00 a 16:00, por coordinación') for i in ('EST-A','EST-B')])
        db.executemany('INSERT OR REPLACE INTO docentes VALUES(?,?,?,?)', [
            (alumno, materia, nombre, atencion)
            for alumno in ('EST-A', 'EST-B')
            for materia, nombre, atencion in [
                ('Ciencias', 'Valeria Mendoza', 'martes, de 14:00 a 15:00, por coordinación'),
                ('Lengua', 'Diego Paredes', 'jueves, de 15:30 a 16:30, por coordinación'),
            ]
        ])
        db.executemany('INSERT OR REPLACE INTO seguimiento VALUES(?,?,?)', [
            ('EST-A', hoy, 'presentó una propuesta para reutilizar agua en el huerto escolar'),
            ('EST-B', hoy, 'destacó en Ciencias al explicar un experimento sobre el ciclo del agua'),
        ])

    agregar_material_de_muestra(db)
    with db:
        agregar_fichas_de_muestra(db)
        agregar_malla_de_muestra(db)
        agregar_nombres_de_representantes(db)

if __name__=='__main__':
    cfg=json.load(sys.stdin)
    with sqlite3.connect(sys.argv[1]) as db:
        inicializar(db,date.fromisoformat(cfg['fecha']),cfg['numeros'],cfg['canal'])
        print('Integridad:',db.execute('PRAGMA integrity_check').fetchone()[0])

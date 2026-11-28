# Investigación sobre comunicación escolar y seguimiento familiar

Compilación del trabajo del chat del 27–28 de noviembre de 2026, anterior a la dramatización. No incluye el guion. Combina evidencia documental, cálculos ilustrativos e hipótesis para validar; no presenta una investigación de campo nacional ni resultados de eficacia del prototipo.

## Índice

1. [Ocho problemas de comunicación](01-problemas-comunicacion.md): categorías exploratorias y métricas.
2. [Impacto económico del retiro](02-impacto-economico.md): valores documentados y supuestos del cálculo.
3. [Traslados en Ecuador](03-traslados-ecuador.md): movilidad entre sostenimientos y límites del conteo.
4. [Permanencia desde inicial](04-permanencia-desde-inicial.md): referencia longitudinal histórica extranjera.
5. [Edades y admisiones](05-edades-y-admisiones.md): puntos de entrada y dato nacional pendiente.
6. [Motivos de cambio](06-motivos-de-cambio.md): economía, gestión y otros motivos.
7. [Insatisfacción con la gestión](07-insatisfaccion-con-la-gestion.md): denominador y diagnóstico propuesto.
8. [Personal administrativo](08-personal-administrativo.md): roles y proporciones comparables.
9. [Responsables del seguimiento](09-responsables-del-seguimiento.md): funciones y necesidades de las familias.

## Flujo de referencia: del conocimiento a la familia

El flujo representa una organización posible; no se ha observado como proceso actual de EIGHT. Cada nodo identifica a la persona por cargo y su deber operativo. Una urgencia activa contacto y protocolos sin esperar al reporte del periodo.

```mermaid
flowchart TD
 E["Persona: estudiante<br/>Cargo: alumno<br/>Deber: expresar experiencias y necesidades"]
 D["Persona: profesor de aula o asignatura<br/>Cargo: docente<br/>Deber: observar, evaluar y registrar evidencias"]
 I["Persona: responsable de asistencia<br/>Cargo: inspector<br/>Deber: registrar faltas, atrasos e incidentes"]
 C["Persona: profesional de acompañamiento<br/>Cargo: DECE<br/>Deber: coordinar apoyo con confidencialidad"]
 T["Persona: docente designado<br/>Cargo: tutor<br/>Deber: reunir información y coordinar seguimiento"]
 A["Persona: autoridad responsable<br/>Cargo: coordinador, vicerrector o rector<br/>Deber: resolver casos escalados y asignar apoyos"]
 P["Persona: padre, madre o representante<br/>Rol: usuario principal<br/>Deber: aportar contexto y participar en acuerdos"]
 N["Necesidad de la familia<br/>Progreso, fortalezas y dificultades<br/>Asistencia, convivencia y bienestar<br/>Acciones, contacto responsable y próxima revisión"]
 S["Persona: responsables asignados<br/>Cargo: tutor, docente, especialista o autoridad<br/>Deber: revisar acuerdos y actualizar resultados"]
 E -->|Expresa su experiencia| T
 E -->|Participa y aprende| D
 D -->|Evidencia académica| T
 I -->|Novedades de asistencia| T
 T -->|Solicita apoyo pertinente| C
 C -->|Orientaciones pertinentes| T
 T -->|Escala el caso| A
 A -->|Define apoyos| T
 T -->|Comunica y escucha| P
 C -->|Contacto especializado cuando corresponde| P
 A -->|Decisiones relevantes| P
 P --- N
 P -->|Contexto y preguntas| T
 T -->|Acciones, responsables y fecha| S
 S -->|Actualización a la familia| P
```

## Dónde puede interrumpirse la comunicación

| Paso | Riesgo a comprobar | Control o dato útil |
| --- | --- | --- |
| Observación a registro | La información solo queda en una conversación | Registro fechado y persona responsable |
| Registro a revisión | Nadie revisa la señal | Responsable de seguimiento y criterio de alerta |
| Áreas a tutor | Datos dispersos o contradictorios | Fuente, fecha de actualización y aclaración |
| Colegio a familia | Mensaje no entregado o poco comprensible | Entrega, comprensión y canal alternativo |
| Familia a colegio | No hay forma clara de responder | Canal de preguntas y persona asignada |
| Acuerdo a revisión | El caso queda abierto | Acciones, responsable, fecha y actualización |

## Implicación para el prototipo JADAI

El agente puede proponerse como canal de consulta y coordinación entre registros autorizados y familias. La información depende de lo que la institución registre: mostrar fecha de actualización, reconocer datos faltantes, derivar casos y comprobar el vínculo representante–estudiante en cada consulta. No asumir que el agente conoce todo ni automatizar sin criterio la divulgación de información sensible.

El README principal describe una simulación con datos ficticios y conexiones pendientes. Esta documentación no cambia ese estado ni demuestra mejora de notas, ahorro o retención.

## Lo que queda por validar

- Frecuencia local de cada problema y canales realmente usados.
- Nueva admisión y permanencia por cohorte, edad y grado.
- Motivos declarados de salida y proporción sin respuesta.
- Plantilla real, estudiantes por tutor y carga de consultas.
- Tiempo entre dificultad, registro, contacto, acuerdo y revisión.
- Qué registros puede consultar cada usuario y quién autoriza ese acceso.

Usar las fuentes y límites de cada documento al presentar cifras. Los estudios de Australia, Estados Unidos y la OCDE no son porcentajes ecuatorianos. Una cifra de intención de cambio no es una tasa de retiro.

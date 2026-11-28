# Aula en WhatsApp · JADAI

Propuesta para el Hackathon EduTech 2026 de EIGHT Academy. Una familia consulta información escolar desde el teléfono que vinculó con el colegio.

## Problema

Para averiguar cómo le fue a su hija, un representante necesita localizar sus notas, identificar quién enseña la materia y encontrar el horario de atención. Cuando la información está repartida entre pantallas o comunicados, una pregunta sencilla puede requerir varias consultas al colegio.

## Usuario

El primer usuario es el representante que necesita información sobre uno o varios estudiantes a su cargo. También contemplamos un acceso para estudiantes que consultan sus propios horarios y actividades. En EIGHT, donde según la mentoría las actividades se realizan en clase, priorizamos notas, malla, convivencia, fichas docentes y experiencias formativas.

## Evidencia recogida

**Mentoría M-01, 27 de noviembre de 2026.** En conversación con el equipo, un mentor de EIGHT explicó que las familias preguntan cómo se relaciona lo aprendido con habilidades de futuro, cómo se desenvuelven sus hijos con otros estudiantes y quiénes son sus profesores. El equipo tomó apuntes sobre la necesidad de dar visibilidad al perfil docente y a las experiencias que ayudan a practicar esas habilidades.

Ese hallazgo orientó el prototipo. Después de consultar las notas, un padre puede preguntar quién enseña Diseño y cuándo puede conversar con esa persona. 

**Entrevista FAM-01, 27 de noviembre de 2026.** Una representante que usa Runachay explicó que busca las calificaciones de una misma materia por partes. A veces se entera de una nota varios días después y le queda menos tiempo para conversar con sus hijos. Al conocer la propuesta, valoró poder hacer ese seguimiento por WhatsApp. [Hallazgos y minutos de la entrevista](docs/entrevista-fam-01.md)

## Arquitectura propuesta

1. WhatsApp Business Cloud entrega el mensaje a n8n. El número del colegio identifica la institución. El remitente se comprueba contra el directorio de contactos previamente verificados por el colegio.
2. Si el representante tiene varios hijos, el asistente pide elegir uno. Antes de cada consulta, n8n comprueba que el vínculo siga vigente y limita la búsqueda a ese estudiante y colegio.
3. Un adaptador consulta el origen configurado por la institución, inicialmente tablas de Excel 365 o vistas de PostgreSQL. El ejemplo de la demo recupera tres calificaciones del mes y la ficha profesional autorizada de la profesora.
4. La respuesta llega al mismo chat en texto, imagen o Excel. La propuesta permite lectura local de adjuntos y un módulo opcional de IA en infraestructura del colegio. Las consultas a una IA externa se limitarían a campos autorizados con referencias temporales.

![Recorrido propuesto del mensaje entre WhatsApp, n8n y la fuente escolar](docs/arquitectura.png)

## Demo interactiva

[Probar la demo web](https://jadai-aula-demo.lacedeno.chatgpt.site). Elige la familia de Jaime o Martín y envía una pregunta escrita o una nota de voz con el micrófono. Hay preguntas sugeridas para explorar notas, tareas, temas, refuerzo y docentes. Los perfiles son ficticios.

La interfaz simula la conversación de WhatsApp. Los mensajes pasan por el flujo [demo-web.json](n8n/demo-web.json), que consulta un servicio escolar y su base SQLite de prueba en AWS. El audio pasa por el servicio de transcripción antes de consultar la misma base. El reconocimiento y las respuestas pueden fallar o no entender una pregunta. La entrega real por WhatsApp usa un flujo independiente.

### Ejecutar y probar

Para probar la web publicada basta un navegador con conexión. Para grabar, permite el micrófono, pulsa el botón para comenzar y vuelve a pulsarlo para enviar. Para revisar la interfaz local abre `track2/demo-web/index.html` mediante un servidor HTTP, por ejemplo `python3 -m http.server 8000` desde la raíz, y visita `/track2/demo-web/`. La interfaz local usa los endpoints publicados de n8n.

Para replicar el backend importa `n8n/demo-web.json`, configura una credencial `httpHeaderAuth` con `Authorization: Bearer <ASR_BEARER>`, ajusta las URL de los servicios y publica el flujo. Los servicios necesitan la base inicializada por `src/colegio/inicializar.py`, `ASR_BEARER` y el servicio de transcripción descrito en `deploy/demo/`. El archivo de datos sintéticos se describe en [data/README.md](data/README.md). La exportación omite credenciales y se deben configurar antes de activar el flujo.

El servicio escolar responde con consultas y reglas deterministas. El servicio de voz usa faster-whisper tiny con base como respaldo en la configuración desplegada. La demo no mide una mejora real de aprendizaje ni sustituye pruebas con familias.

## Equipo

| Integrante | Aporte previsto |
| --- | --- |
| Abrahan · lacedeno11 | Problema, usuario, arquitectura y exposición |
| Eduardo · ivanzambranod | Entrevista, evidencia e impacto |
| Jandony · JdesaG | Flujo de n8n, integración y pruebas |
| Cristian · CrisIntriago | Coordinación del equipo, pitch y registro de entrega |

## Probar la simulación

Descarga el repositorio y abre [la demo de proyección](track2/proyeccion/demo-en-vivo.html) con un navegador. Pulsa **Empezar** y avanza con la flecha derecha. El chat y el recorrido simulado de n8n se muestran en paralelo. Consulta el [plan de commits del equipo](docs/plan-de-commits.md) para ver los hitos de implementación.

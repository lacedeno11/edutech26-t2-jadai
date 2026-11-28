# Aula en WhatsApp · JADAI

Propuesta para el Hackathon EduTech 2026 de EIGHT Academy. Una familia consulta información escolar desde el teléfono que vinculó con el colegio.

## Problema

Para averiguar cómo le fue a su hija, un representante necesita localizar sus notas, identificar quién enseña la materia y encontrar el horario de atención. Cuando la información está repartida entre pantallas o comunicados, una pregunta sencilla puede requerir varias consultas al colegio.

## Usuario

El usuario principal es el padre, madre o representante legal que necesita información sobre un estudiante a su cargo. En EIGHT, según la mentoría, las actividades se realizan en clase. Allí priorizamos notas, malla, convivencia, fichas docentes y experiencias formativas.

## Evidencia recogida

**Mentoría M-01, 27 de noviembre de 2026.** En conversación con el equipo, un mentor de EIGHT explicó que las familias preguntan cómo se relaciona lo aprendido con habilidades de futuro, cómo se desenvuelven sus hijos con otros estudiantes y quiénes son sus profesores. El equipo tomó apuntes sobre la necesidad de dar visibilidad al perfil docente y a las experiencias que ayudan a practicar esas habilidades.

Ese hallazgo orientó el prototipo. Después de consultar las notas, un padre puede preguntar quién enseña Diseño y cuándo puede conversar con esa persona. 

**Entrevista FAM-01, 27 de noviembre de 2026.** Una representante que usa Runachay explicó que busca las calificaciones de una misma materia por partes. A veces se entera de una nota varios días después y le queda menos tiempo para conversar con sus hijos. Al conocer la propuesta, valoró poder hacer ese seguimiento por WhatsApp. [Hallazgos y minutos de la entrevista](docs/entrevista-fam-01.md)

La encuesta exploratoria reunió 33 respuestas. El 36,4 % reportó alguna dificultad al consultar información escolar. La entrevista con una representante documentó el problema de buscar notas por separado. [Encuesta de familias](docs/encuesta-familias.md) · [Investigación del equipo](docs/investigacion/README.md)

## Qué se puede probar hoy

- **WhatsApp.** Un representante vinculado envía texto o una nota de voz y recibe una respuesta sobre su hijo.
- **Web.** El visitante elige una familia ficticia y prueba las mismas consultas con texto o con el micrófono. La selección sirve para la demostración pública.
- **Consultas escolares.** Notas al corte, promedio por materia, conducta, asistencia y su motivo registrado, tareas asignadas hoy y revisadas mañana, libros y páginas, temas de clase, refuerzo basado en notas y fichas profesionales de docentes.

Para probar el recorrido, elige a Martín y pregunta «¿Qué temas está estudiando mi hijo en clase?», «¿Qué páginas tiene que leer para la práctica de fracciones?» o «¿Quién es Diego Paredes?». La ficha publicada incluye la materia, el título profesional, la experiencia y el horario de atención. [Abrir la demo web](https://jadai-aula-demo.lacedeno.chatgpt.site)

## Arquitectura implementada

```mermaid
flowchart LR
    familia["Representante"] --> meta["WhatsApp Business Cloud"]
    visitante["Visitante de la demo"] --> web["Web con familias ficticias"]
    meta --> flujoWhatsApp["Flujo de WhatsApp en n8n Cloud"]
    web --> flujoWeb["Flujo web en n8n Cloud"]

    subgraph aws["Servicios JADAI en AWS"]
        escolar["API escolar"]
        voz["faster-whisper en español"]
        datos[("SQLite con datos de prueba")]
        escolar --> datos
    end

    flujoWhatsApp -->|"Comprobar vínculo y consultar"| escolar
    flujoWhatsApp -->|"Transcribir audio autorizado"| voz
    flujoWeb -->|"Consultar familia de prueba"| escolar
    flujoWeb -->|"Transcribir audio"| voz

    escolar <-->|"Redacción para WhatsApp con registros del alumno"| luna["OpenAI · GPT-6 Luna Fast"]
    flujoWhatsApp -->|"Enviar respuesta"| meta
    flujoWeb -->|"Devolver respuesta"| web
```

### Cómo responde a una nota de voz

```mermaid
sequenceDiagram
    actor Padre as Representante
    participant Meta as WhatsApp Business Cloud
    participant N as n8n Cloud
    participant E as API escolar
    participant W as Whisper en AWS
    participant D as SQLite
    participant L as GPT-6 Luna Fast

    Padre->>Meta: Envía una nota de voz
    Meta->>N: Entrega el evento con remitente, canal e ID del audio
    N->>E: Verifica el vínculo del remitente
    E->>D: Busca el alumno autorizado para ese canal y número
    D-->>E: Devuelve el vínculo
    E-->>N: Autoriza el acceso al audio para la consulta
    N->>Meta: Descarga el archivo de audio
    N->>W: Envía el audio para transcribirlo
    W-->>N: Devuelve la pregunta en texto
    N->>E: Consulta con el remitente verificado y la pregunta
    E->>D: Lee los registros de ese alumno
    D-->>E: Devuelve los datos escolares
    E->>L: Envía pregunta, fecha y registros sintéticos del alumno vinculado
    alt Luna responde a tiempo
        L-->>E: Devuelve la respuesta breve en español
    else Error o espera agotada
        E->>E: Prepara la respuesta con la lógica local
    end
    E-->>N: Devuelve la respuesta preparada
    N->>Meta: Envía la respuesta al mismo chat
    Meta-->>Padre: Entrega el mensaje
```

El texto entra directamente a la API escolar. Allí se valida el vínculo y la consulta antes de leer los registros. Un número sin vínculo recibe instrucciones para activarlo. La transcripción corre en AWS con **faster-whisper Tiny** y reintenta con **Base** cuando la primera lectura carece de vocabulario reconocido por el bot. Para WhatsApp, el servicio consulta SQLite por alumno vinculado y usa GPT-6 Luna con prioridad rápida para redactar la respuesta. Si el modelo no responde a tiempo, la consulta usa el componente local. La demo web utiliza el mismo servicio conversacional para los perfiles ficticios, incluida la ficha docente y la agenda de prueba. [Flujo de WhatsApp](n8n/aula-cloud-consultas.json) · [Flujo web](n8n/demo-web.json) · [Código de transcripción](src/transcribir_audio.py)

### Prueba por WhatsApp y tiempos de respuesta

El 28 de noviembre de 2026 se envió esta pregunta desde WhatsApp al número de prueba de Aula JADAI, con el alumno ficticio Jaime.

> Si hoy solo tenemos diez minutos para repasar con Jaime, ¿qué tema y qué páginas nos recomiendas?

Respuesta recibida en el mismo chat:

> Recomiendo repasar la suma de fracciones con distinto denominador en *Matemáticas en práctica*, págs. 42–45. Es una tarea asignada hoy y se revisa mañana.

| Medición | Resultado | Cómo se obtuvo |
| --- | --- | --- |
| Pregunta y respuesta en WhatsApp | 8,55 s | Diferencia entre las marcas de los dos mensajes en el chat. Una prueba de texto. |
| Preparación de los 12 grupos de registros en SQLite | 4,8 / 1,6 / 1,6 ms | Tres repeticiones posteriores desde el servidor escolar. |
| Petición a Luna desde el servidor hasta recibir la respuesta | 2,06 / 1,34 / 1,03 s | Las mismas tres repeticiones, con el contexto escolar y sin envío por WhatsApp. |

El historial de n8n no mostró una ejecución guardada para el intercambio original. La instrumentación del flujo enlaza los acuses de Meta con el inicio de las notas de voz. Para atribuir la demora de un mensaje de **texto**, queda pendiente registrar también su entrada en n8n, el final de la consulta escolar y el acuse de entrega de Meta. Las repeticiones internas no permiten reconstruir esos tramos del envío original.

El servicio solicita `gpt-6-luna` con `service_tier=priority` (la prueba de API devolvió `fast`) y `store=false`. La espera de lectura configurada es de 3,4 s. La clave se configura en el servidor mediante `OPENAI_API_KEY` o un archivo privado montado en el servicio. [Integración con Luna](src/colegio/luna.py) · [Consulta por alumno autorizado](src/colegio/consultas.py)

## Control de acceso y protección de datos

Para el piloto con un colegio, proponemos que las familias puedan consultar información escolar dentro del chat de WhatsApp. La activación del acceso se hace con un **código de un solo uso**.

1. **Verificar y vincular al representante.** El colegio comprueba qué estudiantes puede consultar cada representante. Desde su cuenta escolar autenticada, el representante genera un código de un solo uso con caducidad y lo envía desde el WhatsApp que quiere vincular.
2. **Autorizar cada consulta.** La API escolar comprueba que la sesión y el vínculo sigan vigentes, y devuelve solo los datos del estudiante y los campos que el colegio autorizó para ese canal. El representante recibe la respuesta en el mismo chat. Si cambia el teléfono o el colegio revoca el vínculo, se invalida el acceso y se exige una nueva vinculación.
3. **Procesar los datos en el servidor del colegio.** n8n, Whisper, la API escolar y la base de datos se alojarían en la red privada del colegio. Meta recibe y entrega los mensajes por WhatsApp Cloud API. Una pasarela HTTPS del colegio valida la firma del webhook antes de entregar el mensaje a n8n. [Webhooks de Meta](https://developers.facebook.com/docs/graph-api/webhooks/getting-started/) · [Condiciones de tratamiento de WhatsApp Business](https://www.whatsapp.com/legal/business-data-processing-terms)

El artículo 25 de la LOPDP incluye los datos de niñas, niños y adolescentes entre las categorías especiales de datos personales. Antes de conectar expedientes reales, el colegio documentará la base jurídica y la finalidad de las consultas por WhatsApp, informará a las familias, delimitará los datos que se pueden enviar y revisará el encargo a JADAI y el tratamiento que realiza Meta. El código acredita el control del número vinculado. El colegio verifica por separado las facultades de representación. [LOPDP de Ecuador, arts. 7, 12, 21, 25 y 33–34](https://www.gob.ec/sites/default/files/regulations/2022-08/Ley-Org%C3%A1nica-Protecci%C3%B3n-Datos-Personales.pdf)

El delegado de protección de datos del colegio participa en el análisis de riesgos. Si corresponde una evaluación de impacto, se completa antes de utilizar datos reales. El piloto prevé limitar la conservación de audios y transcripciones y mantener un registro de accesos con los metadatos necesarios para auditoría. [Reglamento del delegado, art. 10](https://www.spdp.gob.ec/wp-content/uploads/2026/11/28.01.01-SPSP-SPD-2025-0028-R-Reglamento-Delegado-de-Proteccion-de-Datos-Personales-signed.pdf) · [LOPDP, arts. 39–42](https://www.gob.ec/sites/default/files/regulations/2022-08/Ley-Org%C3%A1nica-Protecci%C3%B3n-Datos-Personales.pdf) · [Reforma sobre sistemas de IA de la SPDP](https://www.spdp.gob.ec/wp-content/uploads/2026/10/SPDP-SPD-2026-0037-R.pdf)

La demostración actual utiliza n8n Cloud y AWS con registros escolares ficticios y vínculos de prueba preconfigurados. [Diseño de seguridad y pruebas de aceptación](docs/arquitectura-representantes.md)

### Reservar atención con un docente por WhatsApp

Después de una ficha individual, la familia puede escribir «¿puedo sacar una cita?». La API conserva el docente durante 30 minutos para ese canal, representante y alumno. También se puede pedir «cita con Ana Ríos» directamente. El servicio ofrece hasta tres horarios de 15 minutos dentro de la franja de atención del docente, en hora de Ecuador. La familia elige un número y escribe **CONFIRMO** para reservar. **Mis citas** muestra las próximas reservas del mismo vínculo.

La agenda de demostración se guarda en SQLite en un volumen persistente independiente. Montar un directorio de lectura y escritura para el usuario del servicio en `/agenda`, o configurar `AULA_AGENDA_DB` con una ruta persistente equivalente. La base escolar sigue montada en modo de solo lectura. La reserva se confirma en una transacción con una restricción única por canal, docente e inicio. Esta demo registra la cita en Aula JADAI; la coordinación con el calendario del colegio requiere una integración posterior.

## Qué guarda la base de datos

La base activa es **SQLite**. El JSON del repositorio permite inspeccionar los datos sintéticos. La relación clave es **canal y representante verificado → alumno → registro escolar**.

| Tabla | Campos principales | Para qué se usa |
| --- | --- | --- |
| `alumnos` | ID y nombre | Identificar al estudiante. |
| `vinculos` | Canal, hash del teléfono, alumno y nombre de trato | Identificar al representante y resolver a qué alumno puede consultar. |
| `cortes` | ID y fecha del corte | Elegir el período publicado. |
| `notas` | Alumno, corte, materia, actividad y puntaje | Mostrar calificaciones y calcular el promedio por materia. |
| `conducta` | Alumno, corte y valoración | Mostrar la valoración registrada. |
| `tareas` | Alumno, materia, título, fecha de asignación, fecha de revisión y estado | Distinguir las tareas que dejaron hoy de las que se revisan mañana. |
| `asistencia` | Alumno, fecha, hora, materia, estado y motivo | Mostrar el registro por clase y el motivo cuando el colegio lo informa. |
| `libros` y `libros_por_materia` | ID, título, edición y relación alumno–materia–libro | Encontrar el libro usado en cada materia. |
| `lecturas_tarea` | Alumno, tarea, libro y páginas inicial y final | Indicar qué páginas se leen para cada tarea. |
| `temas_de_clase` | Alumno, materia, tema y fecha de publicación | Responder qué está estudiando. |
| `temas_evaluados` | Alumno, corte, materia, actividad, tema, libro y páginas | Relacionar una nota con el tema evaluado y el material de repaso. |
| `docentes` y `fichas_docentes` | Alumno, materia, docente y horario de atención. Ficha con título, años de docencia, trayectoria, especialidad y edad de muestra. | Explicar quién enseña la materia y cómo contactarlo por coordinación. |
| `seguimiento` | Alumno, día y observación | Resumir avances de la semana que el colegio dejó registrados. |

Por ejemplo, una tarea de fracciones guarda la fecha de asignación y la fecha de revisión por separado. Su lectura apunta a un libro y a un rango de páginas. La recomendación de repaso usa el tema asociado a cada **actividad calificada**, con su nota y las páginas vinculadas. [Ver datos de prueba](data/escuela-pruebas.json) · [Origen y carga de datos](data/README.md) · [Inicializador de SQLite](src/colegio/inicializar.py)

## Demo interactiva

[Probar la demo web](https://jadai-aula-demo.lacedeno.chatgpt.site). Elige la familia de Jaime o Martín y envía una pregunta escrita o una nota de voz con el micrófono. Hay preguntas sugeridas para explorar notas, tareas, temas, refuerzo y docentes. Los perfiles son ficticios.

La interfaz simula la conversación de WhatsApp. Los mensajes pasan por el flujo [demo-web.json](n8n/demo-web.json), que consulta un servicio escolar y su base SQLite de prueba en AWS. El audio pasa por el servicio de transcripción antes de consultar la misma base. El reconocimiento y las respuestas pueden fallar o no entender una pregunta. La entrega real por WhatsApp usa un flujo independiente.

### Desplegar y probar desde cero con Docker Compose

Requisitos: Docker Desktop o Docker Engine con Docker Compose, conexión a internet y una clave de OpenAI con acceso al modelo configurado. La primera compilación descarga las imágenes y los modelos de voz faster-whisper Tiny y Base. El tamaño de la descarga es de varios gigabytes y puede tardar según la conexión.

1. Descarga o clona el repositorio y entra a su carpeta.

   ```bash
   git clone https://github.com/lacedeno11/edutech26-t2-jadai.git
   cd edutech26-t2-jadai
   cp .env.example .env
   ```

2. Edita `.env` y coloca tu clave en `OPENAI_API_KEY`. El modelo predeterminado del Compose es `gpt-4.1-mini`; puedes cambiar `OPENAI_MODEL` por otro modelo de Responses API disponible en tu cuenta. Las peticiones a OpenAI pueden generar cargos según tu cuenta. La clave queda en tu entorno local y el archivo `.env` está excluido de Git.
3. Inicia los servicios:

   ```bash
   docker compose up --build -d
   docker compose logs -f
   ```

4. Abre **http://localhost:8080**, elige a Jaime o Martín y escribe una consulta. Para enviar audio, concede permiso al micrófono, pulsa el botón para comenzar y vuelve a pulsarlo para enviar. Prueba «¿Quién es Diego Paredes?» y después «quiero una cita».
5. Para detener los contenedores ejecuta `docker compose down`. Los volúmenes conservan la base ficticia, la agenda y la configuración de n8n. Para reiniciarlos desde cero, usa `docker compose down -v`.

La web local envía texto y audio a n8n. El flujo se importa y publica al iniciar, consulta la base SQLite sintética y transcribe audio localmente con los modelos incluidos en la imagen. La API escolar utiliza la clave de OpenAI para redactar respuestas con datos del perfil. Si la API falla o supera el tiempo de espera, responde con la lógica local. La web usa `localhost` para acceso y micrófono en el mismo equipo. El puerto se puede cambiar con `DEMO_PORT`.

Para revisar el flujo publicado en n8n Cloud, consulta [demo-web.json](n8n/demo-web.json). La exportación no contiene credenciales. El servicio escolar y la agenda local funcionan con datos ficticios y sin conexión a Meta.


## Próximos módulos

Los siguientes recorridos son propuestas para el piloto. Hoy el bot lee registros de prueba ya cargados en SQLite.

```mermaid
flowchart LR
    sistema["Portal docente, LMS o ERP"] -->|"API autorizada"| importar["Normalizar y validar registros"]
    excel["Archivo Excel institucional"] -->|"Extraer filas y mapear columnas"| importar
    profesor["Docente autenticado"] -->|"Mensaje o nota de voz"| borrador["Interpretar mensaje y preparar borrador"]
    importar --> revisar["Previsualizar cambios y resolver diferencias"]
    borrador --> revisar
    revisar -->|"Confirmar publicación"| oficial[("Registros escolares autorizados")]
    oficial --> consulta["Consulta del representante"]
    consulta -->|"Derivar una pregunta al docente"| profesor
```

### Integración por API con los sistemas del colegio

Un administrador autoriza el acceso al sistema donde los profesores ya registran notas, asistencia, tareas o planificación. El adaptador vincula los identificadores del sistema de origen con los del colegio y trae únicamente los campos necesarios. La primera integración puede ser de lectura. Cada registro conserva su origen y fecha de sincronización, y el bot muestra la fecha de corte cuando corresponde.

- **Ejemplo.** El profesor publica una nueva tarea en la plataforma escolar. La sincronización incorpora materia, curso, consigna, fecha de revisión y lectura asociada. La familia puede consultar cuándo se actualizó.

### Importación de Excel asistida por un agente

Coordinación carga un `.xlsx` y el agente propone equivalencias, como `Código alumno` → alumno y `Páginas a leer` → lectura de la tarea. El sistema valida identificadores, formatos, duplicados y rangos de páginas. La persona responsable revisa qué filas se incorporarían y confirma la carga. El agente trabaja con hojas y valores y las importaciones se registran por lote para poder corregirlas.

- **Ejemplo.** Un Excel trae el promedio, la conducta y la fecha de corte. El agente muestra una vista previa por estudiante y señala las filas con un código desconocido antes de publicar.

### Consulta al docente y carga por mensaje o voz

Si falta un dato, el representante podrá enviar una consulta al docente asignado desde el canal escolar. El docente podrá responder a la familia o dictar una actualización para el registro de su curso. Si el mensaje es de voz, Whisper lo transcribe. El agente propone materia, curso, fecha, título, lectura y destinatarios. El profesor confirma el borrador dentro de sus permisos. La familia solo recibe la información que el colegio decide publicar.

- **Ejemplo.** La profesora dice «Para séptimo, leer las páginas 42 a 45 de Matemáticas en práctica. Lo revisamos el lunes». El sistema le muestra la tarea estructurada con la fecha y el curso antes de guardarla. Una pregunta sobre cómo hacer el ejercicio puede resolverse en la conversación con la profesora.

El acceso docente se limitaría a sus cursos. Las fichas mostrarían información profesional autorizada y las importaciones conservarían quién validó y publicó cada cambio. [Control de acceso y protección de datos](#control-de-acceso-y-protección-de-datos)

## Equipo

| Integrante | Contribución al proyecto | Evidencia en GitHub |
| --- | --- | --- |
| **Abrahan** · `lacedeno11` | Implementación y despliegue del agente, flujos de n8n, integración de voz y consultas a la base escolar. | [Demo web y flujos](https://github.com/lacedeno11/edutech26-t2-jadai/commit/2583a280152ea7b1838565d87c47455774b5e7c9) · [Fichas docentes y datos de AWS](https://github.com/lacedeno11/edutech26-t2-jadai/commit/d32e10fc17a32213d410203f48803f917a7a4c27) |
| **Eduardo** · `ivanzambranod` | Búsqueda de evidencia, encuesta a familias, análisis de respuestas y apoyo en entrevistas. | [Resultados de la encuesta](https://github.com/lacedeno11/edutech26-t2-jadai/commit/2f2d53a3447f7b0e78b4e9dfff8c3e8471b93317) · [Entrevista docente](https://github.com/lacedeno11/edutech26-t2-jadai/commit/7a07e93913d1649ec2c909b38652cf192f6f541b) |
| **Cristhian** · `CrisIntriago` | Narrativa del pitch, guion de la actuación y selección de preguntas para la presentación. | [Guion de tres minutos](https://github.com/lacedeno11/edutech26-t2-jadai/commit/353d06cf6cafac2d37e3913e64eaadb7b136896a) |
| **Jandony** · `JdesaG` | Analizó las entrevistas con familias y seleccionó las preguntas que responde el agente en la demo: resumen semanal, tareas del día, calificaciones, quién enseña la materia, temas de clase y temas para reforzar. | [Análisis de la entrevista FAM-02](https://github.com/lacedeno11/edutech26-t2-jadai/commit/d182bfc6f379dc048ea32ad0f90085c005d5e2b2) · [Investigación aplicada al flujo](https://github.com/lacedeno11/edutech26-t2-jadai/commit/d2e64597c4c2deb1f84f6e1468a2b43b5e692dea) · [Preguntas en la demo](https://jadai-aula-demo.lacedeno.chatgpt.site) |

## Probar la simulación

Descarga el repositorio y abre [la demo de proyección](track2/proyeccion/demo-en-vivo.html) con un navegador. Pulsa **Empezar** y avanza con la flecha derecha. El chat y el recorrido simulado de n8n se muestran en paralelo. Consulta el [plan de commits del equipo](docs/plan-de-commits.md) para ver los hitos de implementación.

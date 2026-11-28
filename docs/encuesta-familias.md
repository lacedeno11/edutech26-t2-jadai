# Encuesta para padres, madres y representantes

## Objetivo

Conocer cómo las familias consultan información escolar, qué dificultades encuentran, cuánto tiempo necesitan y qué canal prefieren para una próxima consulta. Investigación exploratoria del equipo JADAI para el Hackathon EduTech; muestra por conveniencia, sin pretensión de representatividad estadística.

- Fecha de apertura: 27 de noviembre de 2026 (America/Guayaquil).
- [Enlace para responder](https://docs.google.com/forms/d/e/1FAIpQLSeekBEsYpt2I-Sawc_pHNG45pgx7aVrZDw_SprLbSc9lFGbTg/viewform).
- Meta: al menos 30 respuestas reales, una por familia.
- Preguntas 1 a 5: opción múltiple, una sola respuesta, obligatorias.
- Pregunta 6: respuesta corta, opcional.
- No se recopilan correos electrónicos. Se comprobó el acceso desde una ventana privada sin iniciar sesión, con las cinco preguntas obligatorias y la sexta opcional. No se enviaron respuestas de prueba.
- Distribución a cargo de Iván.

## Título y descripción

**¿Cómo consultas la información escolar de tus hijos?**

Somos un equipo del Hackathon EduTech. Queremos conocer tu experiencia al consultar información del colegio. La encuesta es anónima y toma unos 2 minutos. Si tienes varios hijos, piensa en la última consulta que hiciste para uno de ellos. Por favor, evita incluir nombres u otros datos personales.

## Preguntas

### 1. La última vez que necesitaste información del colegio, ¿qué querías saber?

- Calificaciones de una materia
- Asistencia o atrasos
- Tareas o fechas de entrega
- Qué estaba aprendiendo mi hijo/a
- Comportamiento o convivencia
- Quién enseña una materia o cómo contactar al docente
- Otra información
- No recuerdo

### 2. ¿Dónde buscaste primero esa información?

- Plataforma o aplicación del colegio
- Grupo de WhatsApp del curso
- Mensaje directo a un docente o a secretaría
- Correo o comunicado del colegio
- Le pregunté a mi hijo/a
- Otro medio
- No recuerdo

### 3. Aproximadamente, ¿cuánto tardaste en encontrar una respuesta?

- Menos de 5 minutos
- De 5 a 10 minutos
- Más de 10 y hasta 30 minutos
- Más de 30 minutos
- No encontré la respuesta
- No recuerdo

### 4. ¿Cuál fue la principal dificultad en esa consulta?

- No tuve dificultad
- Me costó entrar a la plataforma
- No sabía en qué sección buscar
- Tuve que revisar varias pantallas o mensajes
- La información todavía no estaba publicada o actualizada
- Necesité que alguien me explicara la respuesta
- Otra

### 5. Si pudieras elegir un canal para tu próxima consulta, ¿cuál preferirías?

- Plataforma o aplicación del colegio
- Chat privado de WhatsApp con el asistente del colegio
- Grupo de WhatsApp del curso
- Conversación directa con un docente o con secretaría
- Correo electrónico
- Me es indiferente
- Otro

### 6. Si hoy pudieras hacerle una sola pregunta al colegio sobre tu hijo/a, ¿qué preguntarías?

Respuesta corta, opcional. Escríbela como la harías normalmente, sin nombres.

## Mensaje de invitación

Hola, estamos participando en un hackathon educativo y queremos saber cómo las familias consultan notas, asistencia y otra información del colegio. ¿Nos ayudas con esta encuesta anónima de 2 minutos? https://docs.google.com/forms/d/e/1FAIpQLSeekBEsYpt2I-Sawc_pHNG45pgx7aVrZDw_SprLbSc9lFGbTg/viewform. ¡Gracias!

Solicitar una respuesta por familia. No se exige inicio de sesión ni se activa el límite de una respuesta por cuenta, para mantener el acceso abierto.

## Plan de análisis al alcanzar al menos 30 respuestas

Registrar fecha de corte y total real. Publicar únicamente resultados agregados:

1. **Alguna dificultad:** cantidad que seleccionó cualquier opción distinta de «No tuve dificultad» en la pregunta 4, dividida entre el total de respuestas válidas a esa pregunta.
2. **5 minutos o más (versión vigente):** suma de «De 5 a 10 minutos», «Más de 10 y hasta 30 minutos» y «Más de 30 minutos», dividida entre quienes seleccionaron una de las cuatro franjas numéricas de tiempo de la pregunta 3. Excluir del denominador «No recuerdo» y «No encontré la respuesta»; informar ambas categorías por separado. Las opciones vigentes no permiten calcular exactamente «más de 5 minutos», porque la franja «De 5 a 10 minutos» incluye el límite de 5. Como indicador adicional, se puede calcular «más de 10 minutos» sumando las dos franjas superiores con el mismo denominador.
3. **Preferencia por chat privado de WhatsApp:** cantidad que eligió esa opción en la pregunta 5, dividida entre el total de respuestas válidas a esa pregunta.
4. Identificar dos temas recurrentes en la pregunta abierta y presentar ejemplos anonimizados, si las respuestas permiten identificarlos; no inventar recurrencia.

Expresar cada indicador como cantidad/denominador y porcentaje. No publicar respuestas individuales, nombres, correos ni exportaciones de microdatos. No atribuir representatividad nacional a la muestra.

El segundo commit se realizará cuando existan al menos 30 respuestas reales, con el mensaje: `docs: incorporar resultados de encuesta a familias`.

## Registro de cambios del instrumento

### 27 de noviembre de 2026 — actualización de la pregunta 3

Se comprobó en el editor de Google Forms que Iván modificó las cuatro franjas numéricas de tiempo. Las demás opciones de las preguntas 1 a 5 coinciden con el registro inicial; el enunciado y el carácter opcional de la pregunta 6 se conservan, con su instrucción de anonimización incorporada al texto visible.

Opciones anteriores de la pregunta 3:

- Menos de 2 minutos
- De 2 a 5 minutos
- Más de 5 y hasta 10 minutos
- Más de 10 minutos

Opciones vigentes:

- Menos de 5 minutos
- De 5 a 10 minutos
- Más de 10 y hasta 30 minutos
- Más de 30 minutos

«No encontré la respuesta» y «No recuerdo» no cambiaron. Se actualizó el indicador del plan de análisis a «5 minutos o más» para respetar las nuevas franjas; no se interpretará como «más de 5 minutos».

Al revisar el editor figuraba una respuesta recibida. No se ha determinado si fue enviada antes o después de la modificación, ni se han consultado o publicado sus respuestas individuales. Antes del corte, comprobar si hay respuestas de ambas versiones. Conservar la versión aplicable cuando sea identificable; no asumir que las etiquetas actuales describen respuestas anteriores. No mezclar franjas incompatibles sin una agrupación válida. Si no se puede reconstruir la versión de una respuesta, declarar esa limitación y excluirla del indicador temporal cuando corresponda, indicando el denominador real. Este ajuste documental no modifica el formulario ni elimina respuestas.

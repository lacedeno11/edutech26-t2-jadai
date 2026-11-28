# Uso de IA

El equipo utilizó asistentes de IA para apoyar la programación, la documentación, la revisión y la preparación de la demo.

En WhatsApp, n8n coordina la recepción y el envío. Para notas de voz, faster-whisper transcribe el audio autorizado en español en AWS. El servicio escolar en AWS verifica el vínculo de la familia, consulta SQLite y llama a GPT-6 Luna de OpenAI con prioridad rápida. El modelo recibe la pregunta, la fecha y los registros sintéticos seleccionados para el alumno vinculado. Redacta una respuesta breve en español. El servicio usa la lógica local si el modelo falla o agota el tiempo de espera. La demo web usa la lógica local.

Una respuesta generada puede interpretar mal una consulta. El equipo contrastó la recomendación de repaso con la actividad, el libro y las páginas del registro ficticio, y probó el rechazo de consultas sobre otro alumno. [Prueba por WhatsApp y tiempos](README.md#prueba-por-whatsapp-y-tiempos-de-respuesta) · [Integración en AWS](src/colegio/luna.py)

Los tres retratos del directorio se generaron con ImageGen a partir de descripciones ficticias. El servicio identifica los docentes asignados y proporciona a Luna la ficha individual para responder a consultas profesionales. Cada tarjeta enlaza al perfil institucional de demostración e identifica la imagen como ilustración.

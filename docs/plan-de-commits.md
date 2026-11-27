# Plan de trabajo de JADAI

Cada integrante acepta su invitación y registra únicamente avances propios desde su cuenta. Los mensajes siguientes son propuestas para commits futuros. La mesa técnica confirma la demo mínima del sábado.

| Plazo de Quito | Responsable | Cambio y mensaje propuesto | Comprobación |
| --- | --- | --- | --- |
| Viernes antes de las 19:00 | Eduardo | Añadir la entrevista directa y anónima de una familia al README, en Evidencia recogida. `docs: incorporar hallazgo de entrevista con representante` | Incluir situación real, dificultad y consecuencia. Identificar con un código y parafrasear fielmente. |
| Viernes, tras aceptar invitación | Cristian | Preparar el borrador del pitch con el caso de la familia. `docs: preparar apertura y recorrido del pitch` | Se puede actuar la apertura y pasar al chat con una pregunta concreta. |
| Viernes por la noche | Jandony | Preparar datos de prueba y flujo exportado en n8n. `feat: resolver representante y estudiantes vinculados` | Un número conocido recupera solo sus hijos. Un número desconocido no recibe datos. |
| Viernes por la noche | Jandony | Conectar una fuente escolar y registrar instrucciones en el README. `feat: consultar notas desde la fuente escolar` | Un representante elige estudiante y mes y obtiene las notas que figuran en el origen. |
| Sábado antes de las 12:30 | Jandony + Eduardo | Jandony integra el canal y exporta el flujo sin secretos en n8n/. Eduardo documenta pruebas con registros ficticios en otro commit. `feat: responder consultas por WhatsApp` y `test: verificar consulta y aislamiento entre familias` | Ejecutar el recorrido real desde la entrada del mensaje hasta la respuesta. Repetir con otra familia y cotejar los resultados. |
| Sábado antes de las 14:00 | Abrahan + Cristian | Abrahan documenta la ejecución reproducible. Cristian sube docs/pitch.pdf y verifica la entrega. `docs: documentar ejecución y prueba de la demo` y `docs: incorporar pitch final` | Revisar LICENSE, .env.example, PRIOR_WORK.md, AI_USAGE.md, data/README.md, exportación n8n, diagrama y pitch. Tras el ensayo, etiquetar el commit elegido con entrega, subir el tag y completar el formulario. |

# Datos de demostración

`escuela-pruebas.json` describe dos estudiantes ficticios y sus registros escolares. Incluye notas, tareas, asistencia, asignaciones docentes, fichas profesionales ficticias, conducta, libros, páginas por tarea y temas. La exportación viene de la base de pruebas desplegada en AWS. Los vínculos telefónicos se conservan en la base privada. No contiene datos reales de estudiantes.

`src/colegio/inicializar.py` crea la base SQLite del servicio con fechas relativas a la fecha indicada en su entrada. Su configuración de vínculos se suministra por entrada estándar y utiliza `ASR_BEARER` para calcular los identificadores. No publiques números reales ni claves.

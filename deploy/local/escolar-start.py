"""Initialize the synthetic school once and run its API."""
import os
import sqlite3
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, "/app/colegio")
from inicializar import inicializar

path = Path("/db/escuela.sqlite")
if not path.exists():
    with sqlite3.connect(path) as db:
        inicializar(db, datetime.now(ZoneInfo("America/Guayaquil")).date(), {}, "demo")
os.execv(sys.executable, [sys.executable, "/app/colegio/consultas.py"])

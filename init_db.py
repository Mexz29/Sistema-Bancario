"""Inicializa la base de datos SQLite (crea banco.db con el esquema de schema.sql).

Uso:
    python database/init_db.py           # solo crea tablas vacías
    python database/init_db.py --demo    # además carga datos ficticios
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from sistema_bancario import ARCHIVO_BD, BaseDatos, RepositorioBancario, ServicioBancario  # noqa: E402

if __name__ == "__main__":
    base = BaseDatos()
    if "--demo" in sys.argv:
        ServicioBancario(RepositorioBancario(base)).cargar_datos_demo()
    base.cerrar()
    print(f"Base de datos lista en: {ARCHIVO_BD}")

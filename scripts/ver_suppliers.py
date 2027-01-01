import sys
from pathlib import Path

# Carpeta padre de la carpeta donde está este script
carpeta_padre = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(carpeta_padre))

from database_v1 import Database

db = Database()
print(db.summary())

for s in db.list_suppliers():
    print(s["id"], s["name"], "- productos:", s["product_count"])

db.close()
input()
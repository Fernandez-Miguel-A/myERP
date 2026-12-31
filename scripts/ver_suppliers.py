from database_v1 import Database

db = Database()
print(db.summary())

for s in db.list_suppliers():
    print(s["id"], s["name"], "- productos:", s["product_count"])

db.close()
input()
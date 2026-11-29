from database.db import Database

db = Database()

print("FitZone Database Connected Successfully!")

print(db.get_statistics())

db.close()
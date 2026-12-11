import csv
import os
import random
from datetime import datetime, timedelta

os.makedirs("data", exist_ok=True)
random.seed(42)

genres = ["FICTION", "SCIENCE", "HISTORY", "IT", "CHILDREN"]
statuses = ["ISSUED", "RETURNED", "RETURNED", "OVERDUE", "LOST"]
base_date = datetime(2026, 11, 1, 9, 0, 0)

rows = []
for i in range(1, 519):
    book_code = f"BK-{random.randint(100, 350)}"
    reader_code = f"RD-{random.randint(1000, 1120)}"
    genre = random.choice(genres)
    status = random.choice(statuses)
    issued_at = (base_date + timedelta(days=random.randint(0, 38), hours=random.randint(0, 9), minutes=random.randint(0, 59))).strftime("%Y-%m-%d %H:%M:%S")
    days = random.choice([7, 14, 21, 30])
    fine = random.choice([500, 1000, 1500, 2500]) if status in ("OVERDUE", "LOST") else 0
    rows.append([book_code, reader_code, genre, status, issued_at, days, fine])

header = ["book_code", "reader_code", "genre", "status", "issued_at", "days", "fine"]

with open("data/loans.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(rows)

dirty_rows = [
    ["BK-901", "RD-2001", "IT", "ISSUED", "2026-12-10 10:00:00", "14", "0"],
    ["BK-902", "RD-2002", "fiction", "overdue", "2026-12-10 11:20:00", "7", "1500"],
    ["BK-901", "RD-2001", "IT", "ISSUED", "2026-12-10 10:00:00", "14", "0"],  # дубликат по паре или коду
    ["", "RD-2003", "HISTORY", "RETURNED", "2026-12-10 12:00:00", "14", "0"],  # пустое поле
    ["BK-904", "RD-2004", "COMICS", "ISSUED", "2026-12-10 13:00:00", "14", "0"],  # неверный жанр
    ["BK-905", "RD-2005", "SCIENCE", "RETURNED", "2026-12-10 14:00:00", "-5", "0"],  # отрицательные дни
    ["BK-906", "RD-2006", "CHILDREN", "OVERDUE", "қате-уақыт", "14", "500"],  # неверная дата
]

with open("data/loans_dirty.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(header)
    writer.writerows(dirty_rows)

print("Готово: data/loans.csv (518 строк) и data/loans_dirty.csv")
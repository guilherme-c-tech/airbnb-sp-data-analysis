import csv
import sqlite3

csv_path = "data/raw/listings.csv"
db_path = "data/raw/airbnb.sqlite"

csv.field_size_limit(10_000_000)

with sqlite3.connect(db_path) as conn:
    with open(csv_path, encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file)
        headers = next(reader)

        columns = ", ".join(f'"{col}" TEXT' for col in headers)

        conn.execute("BEGIN")
        conn.execute(f"CREATE TABLE listings_raw ({columns})")

        placeholders = ", ".join("?" for _ in headers)

        conn.executemany(
            f"INSERT INTO listings_raw VALUES ({placeholders})",
            reader
        )

        conn.commit()

print("Importação concluída!")
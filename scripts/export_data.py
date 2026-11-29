import csv
import sqlite3
from pathlib import Path

with sqlite3.connect("data/raw/airbnb.sqlite") as conn:

    invalid_types = conn.execute("""
        SELECT COUNT(*)
        FROM listings_clean
        WHERE typeof(price) NOT IN ('real', 'null')
           OR typeof(rating) NOT IN ('real', 'null')
           OR typeof(number_of_reviews) != 'integer'
           OR typeof(host_listing_count) != 'integer'
           OR typeof(multi_listing_host) != 'integer'
    """).fetchone()[0]

    if invalid_types != 0:
        raise ValueError("Existem tipos numéricos inválidos.")

    cursor = conn.execute("SELECT * FROM listings_clean")

    headers = [column[0] for column in cursor.description]
    rows = cursor.fetchall()

    if len(rows) != 44080 or len(headers) != 7:
        raise ValueError("Dimensionalidade inesperada.")

    Path("data/processed").mkdir(parents=True, exist_ok=True)
    
    with open(
        "data/processed/listings_clean.csv",
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.writer(file)
        writer.writerow(headers)
        writer.writerows(rows)

print("Tipos numéricos validados!")
print(f"Registros exportados: {len(rows)}")
print(f"Colunas exportadas: {len(headers)}")
print("Exportação concluída!")
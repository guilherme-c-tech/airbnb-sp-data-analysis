
import argparse
import csv
import logging
import os
import sqlite3
import tempfile

from collections import Counter
from contextlib import closing
from pathlib import Path

from validate_data import validate_clean


ROOT = Path(__file__).resolve().parents[1]

DEFAULT_DATABASE = ROOT / "data/raw/airbnb.sqlite"
DEFAULT_OUTPUT = ROOT / "data/processed/listings_clean.csv"

logger = logging.getLogger(__name__)


def export_data(database=DEFAULT_DATABASE, output=DEFAULT_OUTPUT):
    database = Path(database).resolve()
    output = Path(output).resolve()

    if database == output:
        raise ValueError("O banco e o arquivo de saída devem ser distintos.")

    output.parent.mkdir(parents=True, exist_ok=True)

    temporary_path = None

    try:
        with closing(
            sqlite3.connect(
                database.as_uri() + "?mode=ro",
                uri=True
            )
        ) as conn:
            conn.execute("PRAGMA query_only = ON")
            conn.execute("BEGIN")

            validate_clean(conn)

            cursor = conn.execute("SELECT * FROM listings_clean")
            headers = [column[0] for column in cursor.description]

            expected_rows = Counter()

            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8-sig",
                newline="",
                suffix=".csv",
                dir=output.parent,
                delete=False
            ) as file:
                temporary_path = Path(file.name)

                writer = csv.writer(file)
                writer.writerow(headers)

                for row in cursor:
                    values = tuple(
                        "" if value is None else str(value)
                        for value in row
                    )

                    writer.writerow(values)
                    expected_rows[values] += 1

        with temporary_path.open(
            encoding="utf-8-sig",
            newline=""
        ) as file:
            reader = csv.reader(file)

            actual_headers = next(reader, [])
            actual_rows = Counter(tuple(row) for row in reader)

        if actual_headers != headers:
            raise ValueError("Cabeçalhos do CSV inconsistentes.")

        if actual_rows != expected_rows:
            raise ValueError("Divergência entre SQLite e CSV.")

        os.replace(temporary_path, output)

        total = sum(expected_rows.values())

        logger.info(
            "Exportação concluída: %d registros, %d colunas",
            total,
            len(headers)
        )

        logger.info("Correspondência SQLite–CSV confirmada.")

        return total

    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def main():
    parser = argparse.ArgumentParser(
        description="Exporta a tabela analítica para CSV."
    )

    parser.add_argument(
        "--database",
        type=Path,
        default=DEFAULT_DATABASE
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT
    )

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

    try:
        export_data(args.database, args.output)
    except (OSError, ValueError, csv.Error, sqlite3.Error) as error:
        logger.error("Falha na exportação: %s", error)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
import argparse
import csv
import logging
import sqlite3

from contextlib import closing
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[1]

DEFAULT_SOURCE = ROOT / "data/raw/listings.csv"
DEFAULT_DATABASE = ROOT / "data/raw/airbnb.sqlite"

REQUIRED_COLUMNS = {
    "id",
    "room_type",
    "neighbourhood_cleansed",
    "price",
    "host_id",
    "review_scores_rating",
    "number_of_reviews",
    "last_scraped",
}

logger = logging.getLogger(__name__)


def validate_headers(headers):
    if not headers:
        raise ValueError("O CSV não possui cabeçalho.")

    if any(not column.strip() for column in headers):
        raise ValueError("O cabeçalho contém colunas sem nome.")

    if len(headers) != len({column.casefold() for column in headers}):
        raise ValueError("O cabeçalho contém colunas duplicadas.")

    missing = REQUIRED_COLUMNS - set(headers)

    if missing:
        raise ValueError(
            f"Colunas obrigatórias ausentes: {', '.join(sorted(missing))}"
        )


def quote_identifier(identifier):
    return '"' + identifier.replace('"', '""') + '"'


def validated_rows(reader, expected_columns):
    for row in reader:
        if len(row) != expected_columns:
            raise ValueError(
                f"Registro inválido na linha {reader.line_num}: "
                f"esperados {expected_columns} campos, "
                f"encontrados {len(row)}."
            )

        yield row


def validate_ingestion(conn):
    total, missing_ids, distinct_ids = conn.execute("""
        SELECT
            COUNT(*),
            COUNT(
                CASE
                    WHEN id IS NULL OR TRIM(id) = ''
                    THEN 1
                END
            ),
            COUNT(DISTINCT TRIM(id))
        FROM listings_raw_staging
    """).fetchone()

    if total == 0:
        raise ValueError("Nenhum registro foi importado.")

    if missing_ids:
        raise ValueError(
            f"Foram encontrados {missing_ids} identificadores ausentes."
        )

    if distinct_ids != total:
        raise ValueError("Foram encontrados identificadores duplicados.")

    return total


def import_data(source=DEFAULT_SOURCE, database=DEFAULT_DATABASE):
    source = Path(source).resolve()
    database = Path(database).resolve()

    start = perf_counter()

    if not source.is_file():
        raise FileNotFoundError(f"Arquivo de origem não encontrado: {source}")

    if source == database:
        raise ValueError("A origem e o banco devem ser arquivos distintos.")

    csv.field_size_limit(10_000_000)

    logger.info("Iniciando ingestão: %s", source.name)

    with source.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.reader(file, strict=True)
        headers = next(reader, [])

        validate_headers(headers)

        logger.info("Cabeçalho validado: %d colunas", len(headers))

        database.parent.mkdir(parents=True, exist_ok=True)

        columns = ", ".join(
            f"{quote_identifier(column)} TEXT"
            for column in headers
        )

        placeholders = ", ".join("?" for _ in headers)

        with closing(sqlite3.connect(database)) as conn:
            with conn:
                conn.execute("BEGIN IMMEDIATE")

                conn.execute(
                    "DROP TABLE IF EXISTS listings_raw_staging"
                )

                conn.execute(
                    f"CREATE TABLE listings_raw_staging ({columns})"
                )

                cursor = conn.executemany(
                    f"INSERT INTO listings_raw_staging "
                    f"VALUES ({placeholders})",
                    validated_rows(reader, len(headers))
                )

                total = validate_ingestion(conn)

                if cursor.rowcount != total:
                    raise ValueError(
                        "Divergência na contagem de registros importados."
                    )

                logger.info("Registros validados: %d", total)

                conn.execute("DROP TABLE IF EXISTS listings_raw")

                conn.execute("""
                    ALTER TABLE listings_raw_staging
                    RENAME TO listings_raw
                """)

    logger.info(
        "Ingestão concluída: %d registros, %d colunas, %.2f segundos",
        total,
        len(headers),
        perf_counter() - start
    )

    return total


def main():
    parser = argparse.ArgumentParser(
        description="Importa o CSV de anúncios para o SQLite."
    )

    parser.add_argument(
        "--source",
        type=Path,
        default=DEFAULT_SOURCE
    )

    parser.add_argument(
        "--database",
        type=Path,
        default=DEFAULT_DATABASE
    )

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    try:
        import_data(args.source, args.database)
    except (OSError, ValueError, csv.Error, sqlite3.Error) as error:
        logger.error("Falha na ingestão: %s", error)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
import argparse
import csv
import logging
import os
import sqlite3
import tempfile

from contextlib import closing
from pathlib import Path
from time import perf_counter

from import_data import import_data
from validate_data import validate_raw
from export_data import export_data


ROOT = Path(__file__).resolve().parents[1]

DEFAULT_SOURCE = ROOT / "data/raw/listings.csv"
DEFAULT_DATABASE = ROOT / "data/raw/airbnb.sqlite"
DEFAULT_OUTPUT = ROOT / "data/processed/listings_clean.csv"

CLEANING_SQL = ROOT / "sql/01_data_cleaning.sql"

logger = logging.getLogger(__name__)


def run_pipeline(
    source=DEFAULT_SOURCE,
    database=DEFAULT_DATABASE,
    output=DEFAULT_OUTPUT
):
    start = perf_counter()

    source = Path(source).resolve()
    database = Path(database).resolve()
    output = Path(output).resolve()

    if len({source, database, output}) != 3:
        raise ValueError("Os caminhos de entrada e saída devem ser distintos.")

    database.parent.mkdir(parents=True, exist_ok=True)
    output.parent.mkdir(parents=True, exist_ok=True)

    cleaning_sql = CLEANING_SQL.read_text(encoding="utf-8-sig")

    with tempfile.TemporaryDirectory(
        dir=database.parent
    ) as database_temp:
        with tempfile.TemporaryDirectory(
            dir=output.parent
        ) as output_temp:

            staged_database = Path(database_temp) / "airbnb.sqlite"
            staged_output = Path(output_temp) / "listings_clean.csv"

            logger.info("[1/4] Ingestão")
            import_data(source, staged_database)

            with closing(
                sqlite3.connect(staged_database)
            ) as conn:

                logger.info("[2/4] Validação dos dados brutos")
                validate_raw(conn)

                logger.info("[3/4] Transformação SQL")
                conn.executescript(cleaning_sql)

            logger.info("[4/4] Validação e exportação")
            total = export_data(
                staged_database,
                staged_output
            )

            os.replace(staged_database, database)
            os.replace(staged_output, output)

    logger.info(
        "Pipeline concluído: %d registros em %.2f segundos",
        total,
        perf_counter() - start
    )

    return total


def main():
    parser = argparse.ArgumentParser(
        description="Executa o pipeline de dados do projeto Airbnb São Paulo."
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

    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT
    )

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    try:
        run_pipeline(
            args.source,
            args.database,
            args.output
        )
    except (OSError, ValueError, csv.Error, sqlite3.Error) as error:
        logger.error("Falha no pipeline: %s", error)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
import argparse
import logging
import math
import re
import sqlite3

from contextlib import closing
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DATABASE = ROOT / "data/raw/airbnb.sqlite"

PRICE_PATTERN = re.compile(
    r"\$?(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)(?:\.[0-9]+)?"
)

DECIMAL_PATTERN = re.compile(r"[0-9]+(?:\.[0-9]+)?")
INTEGER_PATTERN = re.compile(r"[0-9]+")

SQLITE_MAX_INTEGER = 9223372036854775807

logger = logging.getLogger(__name__)


def normalize(value):
    if value is None:
        return ""

    return value.strip(" ")


def valid_price(value):
    if not PRICE_PATTERN.fullmatch(value):
        return False

    numeric = float(value.replace("$", "").replace(",", ""))

    return math.isfinite(numeric) and numeric > 0


def valid_rating(value):
    if not DECIMAL_PATTERN.fullmatch(value):
        return False

    numeric = float(value)

    return math.isfinite(numeric) and 1 <= numeric <= 5


def valid_review_count(value):
    if not INTEGER_PATTERN.fullmatch(value):
        return False

    digits = value.lstrip("0") or "0"

    if len(digits) > 19:
        return False

    return int(digits) <= SQLITE_MAX_INTEGER


def validate_raw(conn):
    start = perf_counter()

    logger.info("Iniciando validação dos dados brutos")

    metrics = {
        "total_records": 0,
        "missing_prices": 0,
        "missing_ratings": 0,
    }

    errors = {
        "invalid_prices": 0,
        "invalid_ratings": 0,
        "invalid_review_counts": 0,
        "missing_hosts": 0,
        "missing_room_types": 0,
        "missing_neighbourhoods": 0,
    }

    cursor = conn.execute("""
        SELECT
            price,
            review_scores_rating,
            number_of_reviews,
            host_id,
            room_type,
            neighbourhood_cleansed
        FROM listings_raw
    """)

    for row in cursor:
        price, rating, reviews, host, room, neighbourhood = (
            normalize(value) for value in row
        )

        metrics["total_records"] += 1

        if not price:
            metrics["missing_prices"] += 1
        elif not valid_price(price):
            errors["invalid_prices"] += 1

        if not rating:
            metrics["missing_ratings"] += 1
        elif not valid_rating(rating):
            errors["invalid_ratings"] += 1

        if not valid_review_count(reviews):
            errors["invalid_review_counts"] += 1

        if not host:
            errors["missing_hosts"] += 1

        if not room:
            errors["missing_room_types"] += 1

        if not neighbourhood:
            errors["missing_neighbourhoods"] += 1

    total, missing_ids, unique_ids = conn.execute("""
        SELECT
            COUNT(*),
            COUNT(
                CASE
                    WHEN id IS NULL OR TRIM(id) = ''
                    THEN 1
                END
            ),
            COUNT(DISTINCT NULLIF(TRIM(id), ''))
        FROM listings_raw
    """).fetchone()

    errors["missing_ids"] = missing_ids
    errors["duplicate_ids"] = total - missing_ids - unique_ids

    for name, count in metrics.items():
        logger.info("%s: %d", name, count)

    for name, count in errors.items():
        if count:
            logger.error("%s: %d", name, count)
        else:
            logger.info("%s: %d", name, count)

    if total == 0:
        raise ValueError("A tabela bruta não possui registros.")

    if total != metrics["total_records"]:
        raise ValueError("Divergência na contagem dos registros.")

    if any(errors.values()):
        failed = ", ".join(
            f"{name}={count}"
            for name, count in errors.items()
            if count
        )

        raise ValueError(f"Falhas de qualidade: {failed}")

    logger.info(
        "Dados brutos aprovados em %.2f segundos",
        perf_counter() - start
    )

    return {**metrics, **errors}




def validate_clean(conn):
    start = perf_counter()

    logger.info("Iniciando validação dos dados tratados")

    expected_columns = [
        "room_type",
        "neighbourhood",
        "price",
        "rating",
        "number_of_reviews",
        "host_listing_count",
        "multi_listing_host",
    ]

    actual_columns = [
        row[1]
        for row in conn.execute(
            "PRAGMA table_info(listings_clean)"
        )
    ]

    if actual_columns != expected_columns:
        raise ValueError(
            "O esquema da tabela analítica não corresponde "
            "ao esquema esperado."
        )

    raw_total, raw_missing_prices, raw_missing_ratings = conn.execute("""
        SELECT
            COUNT(*),
            COUNT(
                CASE WHEN NULLIF(TRIM(price), '') IS NULL
                THEN 1 END
            ),
            COUNT(
                CASE WHEN NULLIF(TRIM(review_scores_rating), '') IS NULL
                THEN 1 END
            )
        FROM listings_raw
    """).fetchone()

    result = conn.execute("""
        SELECT
            COUNT(*) AS total_records,

            COUNT(*) - COUNT(price) AS missing_prices,

            COUNT(*) - COUNT(rating) AS missing_ratings,

            COUNT(
                CASE WHEN
                    TYPEOF(price) NOT IN ('real', 'null')
                    OR TYPEOF(rating) NOT IN ('real', 'null')
                    OR TYPEOF(number_of_reviews) != 'integer'
                    OR TYPEOF(host_listing_count) != 'integer'
                    OR TYPEOF(multi_listing_host) != 'integer'
                THEN 1 END
            ) AS invalid_numeric_types,

            COUNT(
                CASE WHEN price <= 0
                    OR price > 1.7976931348623157e308
                THEN 1 END
            ) AS invalid_prices,

            COUNT(
                CASE WHEN rating NOT BETWEEN 1 AND 5
                THEN 1 END
            ) AS invalid_ratings,

            COUNT(
                CASE WHEN number_of_reviews IS NULL
                    OR number_of_reviews < 0
                THEN 1 END
            ) AS invalid_review_counts,

            COUNT(
                CASE WHEN room_type IS NULL
                    OR TRIM(room_type) = ''
                    OR TYPEOF(room_type) != 'text'
                THEN 1 END
            ) AS invalid_room_types,

            COUNT(
                CASE WHEN neighbourhood IS NULL
                    OR TRIM(neighbourhood) = ''
                    OR TYPEOF(neighbourhood) != 'text'
                THEN 1 END
            ) AS invalid_neighbourhoods,

            COUNT(
                CASE WHEN host_listing_count IS NULL
                    OR host_listing_count < 1
                THEN 1 END
            ) AS invalid_host_counts,

            COUNT(
                CASE WHEN multi_listing_host IS NULL
                    OR multi_listing_host NOT IN (0, 1)
                    OR multi_listing_host !=
                        CASE WHEN host_listing_count > 1
                        THEN 1 ELSE 0 END
                THEN 1 END
            ) AS invalid_host_flags,

            COUNT(
                CASE WHEN multi_listing_host = 1
                THEN 1 END
            ) AS multi_host_listings

        FROM listings_clean
    """)

    metrics = dict(
        zip(
            [column[0] for column in result.description],
            result.fetchone()
        )
    )

    expected_multi_host = conn.execute("""
        WITH hosts AS (
            SELECT
                TRIM(host_id) AS host_id,
                COUNT(*) AS listing_count
            FROM listings_raw
            WHERE NULLIF(TRIM(host_id), '') IS NOT NULL
            GROUP BY TRIM(host_id)
        )
        SELECT COALESCE(SUM(listing_count), 0)
        FROM hosts
        WHERE listing_count > 1
    """).fetchone()[0]

    errors = {
        name: count
        for name, count in metrics.items()
        if name.startswith("invalid_")
    }

    errors.update({
        "record_count_difference": abs(
            raw_total - metrics["total_records"]
        ),
        "missing_price_difference": abs(
            raw_missing_prices - metrics["missing_prices"]
        ),
        "missing_rating_difference": abs(
            raw_missing_ratings - metrics["missing_ratings"]
        ),
        "multi_host_difference": abs(
            expected_multi_host - metrics["multi_host_listings"]
        ),
    })

    for name, count in metrics.items():
        if not name.startswith("invalid_"):
            logger.info("%s: %d", name, count)

    for name, count in errors.items():
        if count:
            logger.error("%s: %d", name, count)
        else:
            logger.info("%s: %d", name, count)

    if raw_total == 0 or metrics["total_records"] == 0:
        raise ValueError("A base analítica não possui registros.")

    if any(errors.values()):
        failed = ", ".join(
            f"{name}={count}"
            for name, count in errors.items()
            if count
        )

        raise ValueError(f"Falhas de qualidade: {failed}")

    logger.info(
        "Dados tratados aprovados em %.2f segundos",
        perf_counter() - start
    )

    return {**metrics, **errors}


def main():
    parser = argparse.ArgumentParser(
        description="Valida os dados brutos e tratados."
    )

    parser.add_argument(
        "--database",
        type=Path,
        default=DEFAULT_DATABASE
    )

    parser.add_argument(
        "--stage",
        choices=["raw", "clean", "both"],
        default="raw",
        help="Etapa de validação a ser executada."
    )

    args = parser.parse_args()

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    try:
        database = args.database.resolve()

        with closing(
            sqlite3.connect(
                database.as_uri() + "?mode=ro",
                uri=True
            )
        ) as conn:
            conn.execute("PRAGMA query_only = ON")

            if args.stage in ("raw", "both"):
                validate_raw(conn)

            if args.stage in ("clean", "both"):
                validate_clean(conn)

    except (OSError, ValueError, sqlite3.Error) as error:
        logger.error("Falha na validação: %s", error)
        return 1

    return 0



if __name__ == "__main__":
    raise SystemExit(main())
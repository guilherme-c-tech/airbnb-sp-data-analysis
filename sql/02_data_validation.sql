-- Microprojeto: Airbnb São Paulo
-- Tarefa 2: Validação da limpeza e transformação dos dados
-- Fonte: listings_raw e listings_clean
-- Destino: Resultados da validação

-- 1. Missing value transformation

SELECT
    COUNT(
        CASE WHEN NULLIF(TRIM(price), '') IS NULL
        THEN 1 END
    ) AS null_prices,

    COUNT(
        CASE WHEN NULLIF(TRIM(review_scores_rating), '') IS NULL
        THEN 1 END
    ) AS null_ratings

FROM listings_raw;


-- 2. Price format validation before numeric conversion

WITH prices AS (
    SELECT
        NULLIF(
            REPLACE(REPLACE(TRIM(price), '$', ''), ',', ''),
            ''
        ) AS price_processed
    FROM listings_raw
)

SELECT
    COUNT(price_processed) AS available_prices,

    COUNT(
        CASE WHEN price_processed GLOB '*[^0-9.]*'
        THEN 1 END
    ) AS invalid_characters,

    COUNT(
        CASE WHEN LENGTH(price_processed) -
            LENGTH(REPLACE(price_processed, '.', '')) > 1
        THEN 1 END
    ) AS multiple_decimal_points,

    COUNT(
        CASE WHEN price_processed NOT GLOB '*[0-9]*'
        THEN 1 END
    ) AS missing_digits

FROM prices;


-- 3. Price conversion and type distribution

WITH prices AS (
    SELECT
        CAST(
            NULLIF(
                REPLACE(REPLACE(TRIM(price), '$', ''), ',', ''),
                ''
            ) AS REAL
        ) AS price_numeric
    FROM listings_raw
)

SELECT
    TYPEOF(price_numeric) AS data_type,
    COUNT(*) AS total
FROM prices
GROUP BY TYPEOF(price_numeric);


-- 4. Review count and rating validation

SELECT
    COUNT(
        CASE WHEN TRIM(number_of_reviews) GLOB '*[^0-9]*'
        THEN 1 END
    ) AS invalid_reviews,

    COUNT(
        CASE WHEN TRIM(review_scores_rating) != ''
            AND (
                TRIM(review_scores_rating) GLOB '*[^0-9.]*'
                OR TRIM(review_scores_rating) NOT GLOB '*[0-9]*'
                OR LENGTH(TRIM(review_scores_rating)) -
                   LENGTH(REPLACE(TRIM(review_scores_rating), '.', '')) > 1
                OR CAST(review_scores_rating AS REAL) > 5
            )
        THEN 1 END
    ) AS invalid_ratings

FROM listings_raw;


-- 5. Record count reconciliation

SELECT
    (SELECT COUNT(*) FROM listings_raw) AS raw_records,
    (SELECT COUNT(*) FROM listings_clean) AS clean_records,
    (SELECT COUNT(*) FROM listings_raw) -
    (SELECT COUNT(*) FROM listings_clean) AS difference;


-- 6. Clean dataset quality indicators

SELECT
    COUNT(*) AS total_records,
    COUNT(price) AS available_prices,
    COUNT(*) - COUNT(price) AS null_prices,
    COUNT(rating) AS available_ratings,
    COUNT(*) - COUNT(rating) AS null_ratings,

    COUNT(
        CASE WHEN multi_listing_host = 1
        THEN 1 END
    ) AS multi_host_listings,

    COUNT(
        CASE WHEN multi_listing_host IS NULL
        THEN 1 END
    ) AS unknown_hosts,

    COUNT(
        CASE WHEN number_of_reviews IS NULL
        THEN 1 END
    ) AS unknown_reviews,

    COUNT(
        CASE WHEN price <= 0
        THEN 1 END
    ) AS non_positive_prices

FROM listings_clean;


-- 7. Numeric storage type validation

SELECT COUNT(*) AS invalid_numeric_types
FROM listings_clean
WHERE TYPEOF(price) NOT IN ('real', 'null')
   OR TYPEOF(rating) NOT IN ('real', 'null')
   OR TYPEOF(number_of_reviews) != 'integer'
   OR TYPEOF(host_listing_count) != 'integer'
   OR TYPEOF(multi_listing_host) != 'integer';


-- 8. Final table schema

PRAGMA table_info(listings_clean);
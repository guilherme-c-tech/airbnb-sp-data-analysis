-- Microprojeto: Airbnb São Paulo
-- Tarefa 1: Carga e perfil dos dados
-- Fonte: listings_raw
-- Destino: Resultados do perfilamento

-- 1. Total number of records

SELECT COUNT(*) AS total_records
FROM listings_raw;


-- 2. Total number of columns

SELECT COUNT(*) AS total_columns
FROM pragma_table_info('listings_raw');


-- 3. Distribution of declared data types

SELECT
    type,
    COUNT(*) AS total_columns
FROM pragma_table_info('listings_raw')
GROUP BY type;


-- 4. Listing ID cardinality

SELECT COUNT(DISTINCT id) AS unique_listings
FROM listings_raw;


-- 5. Missing listing IDs

SELECT COUNT(*) AS missing_ids
FROM listings_raw
WHERE id IS NULL OR TRIM(id) = '';


-- 6. Duplicate listing IDs

SELECT
    id,
    COUNT(*) AS occurrences
FROM listings_raw
GROUP BY id
HAVING COUNT(*) > 1;


-- 7. Missing prices (PQ-01)

SELECT COUNT(*) AS missing_prices
FROM listings_raw
WHERE price IS NULL OR TRIM(price) = '';


-- 8. Available prices

SELECT COUNT(*) AS available_prices
FROM listings_raw
WHERE price IS NOT NULL AND TRIM(price) != '';


-- 9. Missing ratings (PQ-02)

SELECT COUNT(*) AS missing_ratings
FROM listings_raw
WHERE review_scores_rating IS NULL
   OR TRIM(review_scores_rating) = '';


-- 10. Available ratings

SELECT COUNT(*) AS available_ratings
FROM listings_raw
WHERE review_scores_rating IS NOT NULL
  AND TRIM(review_scores_rating) != '';


-- 11. Prices with currency formatting (PQ-03)

SELECT COUNT(*) AS formatted_prices
FROM listings_raw
WHERE price LIKE '$%';
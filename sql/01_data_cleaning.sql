-- Microprojeto: Airbnb São Paulo
-- Tarefa 2: Limpeza e transformação dos dados
-- Fonte: listings_raw
-- Destino: listings_clean

BEGIN TRANSACTION;

DROP TABLE IF EXISTS listings_clean;

CREATE TABLE listings_clean AS

-- Calcula a quantidade de anúncios por anfitrião
WITH hosts AS (
    SELECT
        TRIM(host_id) AS host_id,
        COUNT(*) AS host_listing_count
    FROM listings_raw
    WHERE NULLIF(TRIM(host_id), '') IS NOT NULL
    GROUP BY TRIM(host_id)
)

SELECT
    -- Atributos categóricos
    NULLIF(TRIM(l.room_type), '') AS room_type,
    NULLIF(TRIM(l.neighbourhood_cleansed), '') AS neighbourhood,

    -- PQ-01 e PQ-03: tratamento e conversão dos preços
    CAST(
        NULLIF(
            REPLACE(REPLACE(TRIM(l.price), '$', ''), ',', ''),
            ''
        ) AS REAL
    ) AS price,

    -- PQ-02: tratamento das notas ausentes
    CAST(
        NULLIF(TRIM(l.review_scores_rating), '')
        AS REAL
    ) AS rating,

    -- Conversão da quantidade de avaliações
    CAST(
        NULLIF(TRIM(l.number_of_reviews), '')
        AS INTEGER
    ) AS number_of_reviews,

    -- Atributos derivados para preservar a privacidade
    h.host_listing_count,

    CASE
        WHEN h.host_listing_count IS NULL THEN NULL
        WHEN h.host_listing_count > 1 THEN 1
        ELSE 0
    END AS multi_listing_host

FROM listings_raw AS l

LEFT JOIN hosts AS h
    ON TRIM(l.host_id) = h.host_id;

COMMIT;
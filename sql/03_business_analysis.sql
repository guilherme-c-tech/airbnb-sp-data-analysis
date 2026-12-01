-- Projeto: Airbnb São Paulo
-- Tarefa 3: Análise de negócio e conferência independente
-- Fonte: listings_clean
-- Destino: Resultados analíticos para conferência com o Power BI

-- P1: Distribuição por tipo de quarto

SELECT
    room_type,
    COUNT(*) AS total,
    ROUND(
        100.0 * COUNT(*) /
        (SELECT COUNT(*) FROM listings_clean), 2
    ) AS percentual
FROM listings_clean
GROUP BY room_type
ORDER BY total DESC;


-- P2: Dez bairros mais caros e mais baratos

WITH bairros AS (
    SELECT
        neighbourhood,
        COUNT(*) AS total,
        AVG(price) AS preco_medio
    FROM listings_clean
    WHERE neighbourhood IS NOT NULL
    GROUP BY neighbourhood
    HAVING COUNT(*) >= 30
       AND COUNT(price) > 0
),
ranking AS (
    SELECT *,
        ROW_NUMBER() OVER (
            ORDER BY preco_medio DESC, neighbourhood ASC
        ) AS top_rank,
        ROW_NUMBER() OVER (
            ORDER BY preco_medio ASC, neighbourhood ASC
        ) AS bottom_rank
    FROM bairros
)

SELECT
    neighbourhood,
    total,
    ROUND(preco_medio, 2) AS preco_medio,
    top_rank,
    bottom_rank
FROM ranking
WHERE top_rank <= 10 OR bottom_rank <= 10
ORDER BY ranking.preco_medio DESC, neighbourhood ASC;


-- P3: Dez bairros com mais anúncios

SELECT
    neighbourhood,
    COUNT(*) AS total,
    ROUND(
        100.0 * COUNT(*) /
        (SELECT COUNT(*) FROM listings_clean), 2
    ) AS percentual
FROM listings_clean
WHERE neighbourhood IS NOT NULL
GROUP BY neighbourhood
ORDER BY total DESC, neighbourhood ASC
LIMIT 10;


-- P4: Concentração de anúncios por anfitrião

SELECT
    multi_listing_host,
    COUNT(*) AS total,
    ROUND(
        100.0 * COUNT(*) /
        (SELECT COUNT(*) FROM listings_clean), 2
    ) AS percentual
FROM listings_clean
GROUP BY multi_listing_host;


-- P5: Nota média por tipo de quarto

SELECT
    room_type,
    ROUND(AVG(rating), 2) AS nota_media,
    COUNT(*) AS anuncios_elegiveis
FROM listings_clean
WHERE number_of_reviews > 0
  AND rating BETWEEN 1 AND 5
GROUP BY room_type
ORDER BY nota_media DESC;


-- P5: Total de anúncios excluídos

SELECT
    COUNT(*) AS anuncios_excluidos
FROM listings_clean
WHERE number_of_reviews <= 0
   OR number_of_reviews IS NULL
   OR rating IS NULL
   OR rating NOT BETWEEN 1 AND 5;
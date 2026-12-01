-- Projeto: Airbnb São Paulo
-- Tarefa 4: Dashboard e validação funcional
-- Fonte: listings_clean
-- Destino: Resultados para conferência com o Power BI

-- 1. Dashboard validation under different filter contexts

WITH cenarios (cenario, tipo, bairro) AS (
    VALUES
        ('Geral', NULL, NULL),
        ('Private room', 'Private room', NULL),
        ('Itaim Bibi', NULL, 'Itaim Bibi'),
        ('Filtro combinado', 'Private room', 'Itaim Bibi')
)

SELECT
    c.cenario,
    COUNT(*) AS total_anuncios,
    COUNT(DISTINCT l.neighbourhood) AS total_bairros,
    ROUND(AVG(l.price), 2) AS preco_medio,

    ROUND(
        AVG(
            CASE
                WHEN l.number_of_reviews > 0
                    AND l.rating BETWEEN 1 AND 5
                THEN l.rating
            END
        ), 2
    ) AS nota_media,

    SUM(l.multi_listing_host) AS anuncios_multi_host,

    ROUND(
        100.0 * SUM(l.multi_listing_host) / COUNT(*),
        2
    ) AS pct_multi_host,

    COUNT(*) - COUNT(
        CASE
            WHEN l.number_of_reviews > 0
                AND l.rating BETWEEN 1 AND 5
            THEN 1
        END
    ) AS anuncios_excluidos

FROM cenarios AS c

JOIN listings_clean AS l
    ON (c.tipo IS NULL OR l.room_type = c.tipo)
    AND (c.bairro IS NULL OR l.neighbourhood = c.bairro)

GROUP BY c.cenario;
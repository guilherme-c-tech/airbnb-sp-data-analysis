# Tarefa 1 — Carga e perfil dos dados

## 1. Objetivo

Analisar os anúncios do Airbnb em São Paulo, utilizando Power BI para construir visualizações e SQL para realizar cálculos independentes de validação.

O projeto busca compreender a distribuição geográfica dos anúncios, os tipos de acomodação, os preços, a concentração de anúncios por anfitrião e as avaliações dos hóspedes.

## 2. Perguntas de negócio

1. Qual é a quantidade de anúncios por tipo de quarto e qual é a participação percentual de cada categoria?

2. Qual é o preço médio dos anúncios por bairro, considerando apenas bairros com pelo menos 30 anúncios? Quais são os 10 bairros mais caros e os 10 mais baratos?

3. Quais são os 10 bairros com maior quantidade de anúncios e qual é a participação percentual de cada um em relação ao total?

4. Qual é o percentual de anúncios que pertencem a anfitriões com mais de um anúncio?

5. Qual é a nota média por tipo de quarto, excluindo anúncios sem avaliações? Quantos anúncios foram excluídos desse cálculo?

## 3. Descrição do dataset

- **Fonte:** Inside Airbnb.
- **Arquivo:** `listings.csv`.
- **Localidade:** São Paulo, Brasil.
- **Formato:** CSV.
- **Codificação:** UTF-8.
- **Quantidade de registros:** 44.080.
- **Quantidade de colunas:** 90.
- **Granularidade:** um registro por anúncio.
- **Identificador:** `id`.

Os dados foram importados para o SQLite na tabela `listings_raw`, preservando a representação textual original dos atributos.

## 4. Validação independente

| Indicador | Python | SQLite | Diferença |
|---|---:|---:|---:|
| Registros | 44.080 | 44.080 | 0 |
| Colunas | 90 | 90 | 0 |

A integridade do arquivo também foi verificada mediante comparação dos hashes SHA-256 antes e depois da migração.

### Validação dos identificadores

| Indicador | Resultado |
|---|---:|
| Total de registros | 44.080 |
| IDs distintos | 44.080 |
| IDs ausentes | 0 |
| IDs duplicados | 0 |

Os resultados confirmam a granularidade esperada de um registro por anúncio.

## 5. Seleção de atributos

Dos 90 atributos disponíveis, foram selecionados dez para análise, validação e documentação.

| Coluna | Justificativa | Aplicação |
|---|---|---|
| `id` | Identificar unicamente cada anúncio. | Perguntas 1 a 5 |
| `room_type` | Classificar os tipos de acomodação. | Perguntas 1 e 5 |
| `price` | Calcular o preço médio dos anúncios. | Pergunta 2 |
| `neighbourhood_cleansed` | Identificar e agrupar os bairros. | Perguntas 2 e 3 |
| `host_id` | Identificar anúncios pertencentes ao mesmo anfitrião, exclusivamente para processamento local. | Pergunta 4 |
| `review_scores_rating` | Identificar a avaliação geral dos anúncios. | Pergunta 5 |
| `number_of_reviews` | Identificar anúncios com e sem avaliações. | Pergunta 5 |
| `calculated_host_listings_count` | Auxiliar na validação da quantidade de anúncios por anfitrião. | Validação da pergunta 4 |
| `last_scraped` | Identificar a data de coleta dos registros. | Documentação e limitações |
| `price_quote_price_per_night` | Auxiliar na investigação e validação dos preços. | Validação da pergunta 2 |

## 6. Problemas e limitações de qualidade

| Código | Problema | Registros afetados | Percentual |
|---|---|---:|---:|
| PQ-01 | Preços ausentes | 1.539 | 3,49% |
| PQ-02 | Notas gerais ausentes | 5.810 | 13,18% |
| PQ-03 | Preços armazenados como texto com prefixo monetário | 42.541 | 96,51% |

### PQ-01 — Preços ausentes

Dos 44.080 anúncios, 42.541 possuem preços preenchidos e 1.539 possuem preços ausentes.

**Impacto:** impossibilidade de utilizar diretamente os registros sem preço no cálculo do preço médio.

### PQ-02 — Notas gerais ausentes

Dos 44.080 anúncios, 38.270 possuem notas preenchidas e 5.810 possuem notas ausentes.

**Impacto:** necessidade de estabelecer critérios de inclusão dos anúncios no cálculo da nota média.

A ausência de nota pode representar uma característica legítima de anúncios ainda não avaliados, e não necessariamente um erro da fonte.

### PQ-03 — Formatação monetária textual

Todos os 42.541 registros com preços preenchidos apresentam o prefixo monetário `$`.

**Impacto:** necessidade de transformação para um tipo numérico adequado antes da realização de operações matemáticas.

A presença do prefixo monetário não garante, isoladamente, que todos os preços sejam numericamente válidos.

## 7. Conclusão

O perfilamento permitiu compreender a estrutura, a granularidade, a integridade e as principais limitações analíticas do dataset.

Foram identificados dez atributos relevantes para responder às perguntas de negócio, validar os resultados e documentar as limitações da análise.

As contagens dos problemas foram obtidas mediante consultas SQL na tabela bruta. Um mesmo registro pode apresentar mais de um problema.

Nenhuma transformação ou exclusão de registros foi realizada durante esta etapa. As decisões de tratamento serão documentadas na Tarefa 2 - Limpeza dos dados.
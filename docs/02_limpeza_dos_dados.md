# Tarefa 2 — Limpeza e preparação dos dados

## 1. Objetivo

Preparar uma tabela adequada para responder às cinco perguntas de negócio definidas no microprojeto, tratando os problemas identificados durante o perfilamento, convertendo os atributos numéricos e minimizando a exposição de dados pessoais.

A limpeza foi realizada utilizando SQL no SQLite, preservando integralmente a tabela original `listings_raw`.

## 2. Quadro de decisões de limpeza

| Código | Problema | Registros afetados | Regra aplicada | Justificativa |
|---|---|---:|---|---|
| PQ-01 | Preços ausentes | 1.539 | Converter valores vazios em NULL utilizando TRIM e NULLIF. | Preservar os anúncios para outras análises sem introduzir preços fictícios. |
| PQ-02 | Notas gerais ausentes | 5.810 | Converter valores vazios em NULL utilizando TRIM e NULLIF. | Evitar interpretar a ausência de avaliação como uma nota igual a zero. |
| PQ-03 | Preços com formatação monetária textual | 42.541 | Remover símbolos monetários e separadores de milhares utilizando REPLACE e converter os valores para REAL utilizando CAST. | Permitir operações matemáticas e agregações sobre os preços. |

Nenhum registro foi excluído durante a limpeza.

## 3. Transformações complementares

- Conversão das notas gerais para REAL.
- Conversão das quantidades de avaliações para INTEGER.
- Remoção de espaços nas extremidades dos atributos utilizados.
- Criação da coluna `host_listing_count`, contendo a quantidade de anúncios de cada anfitrião no dataset.
- Criação da coluna `multi_listing_host`, indicando se o anfitrião possui mais de um anúncio.
- Remoção dos identificadores originais, nomes, URLs, biografias, coordenadas e demais atributos desnecessários para a análise.

Os identificadores de anfitriões foram utilizados exclusivamente no processamento local e não fazem parte da tabela analítica.

A classificação de múltiplos anúncios considera o conjunto completo de anúncios de São Paulo presente na coleta, independentemente de filtros posteriores do dashboard.

## 4. Estrutura da tabela analítica

**Tabela:** `listings_clean`.

| Coluna | Tipo lógico | Descrição |
|---|---|---|
| `room_type` | TEXT | Tipo de acomodação. |
| `neighbourhood` | TEXT | Bairro conforme classificação da fonte. |
| `price` | REAL | Preço numérico do anúncio. |
| `rating` | REAL | Nota geral do anúncio. |
| `number_of_reviews` | INTEGER | Quantidade de avaliações. |
| `host_listing_count` | INTEGER | Quantidade de anúncios do anfitrião no dataset. |
| `multi_listing_host` | INTEGER | Indicador binário de anfitriões com múltiplos anúncios. |

## 5. Validação das transformações

| Indicador | Antes | Depois |
|---|---:|---:|
| Registros | 44.080 | 44.080 |
| Colunas | 90 | 7 |
| Preços preenchidos | 42.541 | 42.541 |
| Preços ausentes | 1.539 | 1.539 |
| Notas preenchidas | 38.270 | 38.270 |
| Notas ausentes | 5.810 | 5.810 |
| Registros excluídos | — | 0 |

### Verificações complementares

| Verificação | Registros afetados |
|---|---:|
| Caracteres indevidos nos preços após remoção da formatação | 0 |
| Preços processados com múltiplos pontos decimais | 0 |
| Preços processados sem dígitos numéricos | 0 |
| Preços negativos ou iguais a zero | 0 |
| Notas com formatos inválidos nos testes realizados | 0 |
| Quantidades de avaliações com caracteres inválidos | 0 |
| Anfitriões não identificados | 0 |
| Quantidades de avaliações desconhecidas | 0 |

Os testes realizados confirmam a adequação estrutural dos valores às transformações propostas, mas não garantem a exatidão das informações fornecidas pela fonte.

## 6. Privacidade e rastreabilidade

A preparação dos dados seguiu o princípio de minimização, mantendo somente os atributos necessários à análise.

Os dados brutos permanecem preservados localmente. As consultas de limpeza permitem reproduzir a criação da tabela analítica a partir da tabela original.

## 7. Conclusão

A preparação resultou em uma tabela analítica com 44.080 registros e 7 colunas, preservando 100% dos anúncios e reduzindo a quantidade de atributos em 92,22%.

Os valores ausentes foram preservados, os atributos numéricos foram transformados e os identificadores pessoais originais foram removidos da tabela analítica.

O dataset preparado será exportado para `data/processed/listings_clean.csv`, mediante validação final dos tipos numéricos e da dimensionalidade.
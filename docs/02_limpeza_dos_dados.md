# Tarefa 2 — Limpeza e preparação dos dados

## 1. Objetivo

Preparar uma base que permita responder às cinco perguntas da [Tarefa 1](01_perfil_dos_dados.md), tratando os problemas de qualidade identificados e mantendo apenas os atributos necessários à análise.

A transformação é executada no SQLite por meio de [`01_data_cleaning.sql`](../sql/01_data_cleaning.sql). As consultas de conferência estão em [`02_data_validation.sql`](../sql/02_data_validation.sql).

## 2. Decisões de limpeza

| Código | Problema | Registros afetados | Regra aplicada | Justificativa |
|---|---|---:|---|---|
| PQ-01 | Preços ausentes | 1.539 | Converter valores vazios em `NULL` com `TRIM` e `NULLIF`. | Manter os anúncios nas demais análises sem imputar preços. |
| PQ-02 | Notas gerais ausentes | 5.810 | Converter valores vazios em `NULL` com `TRIM` e `NULLIF`. | Não confundir ausência de avaliação com nota zero. |
| PQ-03 | Preços com formatação monetária textual | 42.541 | Remover `$` e vírgulas com `REPLACE` e converter para `REAL` com `CAST`. | Permitir cálculos e agregações numéricas. |

Não houve exclusão de registros. Cada análise utiliza seus próprios critérios de elegibilidade.

## 3. Transformações complementares

Além das regras anteriores, o SQL remove espaços nas extremidades dos atributos utilizados, converte `review_scores_rating` para `REAL` e `number_of_reviews` para `INTEGER`. Os atributos `neighbourhood_cleansed` e `review_scores_rating` passam a ser chamados de `neighbourhood` e `rating`.

### Classificação dos anfitriões

O agrupamento por `host_id` gera a quantidade de anúncios de cada anfitrião (`host_listing_count`). Um `LEFT JOIN` associa essa contagem aos registros originais, preservando os anúncios mesmo que o anfitrião não possa ser identificado.

| `multi_listing_host` | Significado |
|---|---|
| `0` | Um anúncio no dataset. |
| `1` | Mais de um anúncio no dataset. |
| `NULL` | Classificação indisponível. |

Não existem classificações indisponíveis na coleta analisada. A classificação é calculada sobre toda a base de São Paulo e permanece fixa quando os filtros do relatório são alterados. Ela não indica quantos imóveis distintos o anfitrião possui.

### Preservação da origem

O script utiliza uma transação e recria `listings_clean` com `DROP TABLE IF EXISTS` e `CREATE TABLE AS SELECT`, sem alterar `listings_raw`. A transformação pode ser repetida sobre a mesma base bruta.

## 4. Estrutura da tabela analítica

**Tabela:** `listings_clean` — um registro por anúncio da base original.

| Coluna | Tipo lógico | Descrição |
|---|---|---|
| `room_type` | `TEXT` | Tipo de acomodação. |
| `neighbourhood` | `TEXT` | Bairro conforme a fonte. |
| `price` | `REAL` | Preço anunciado por diária. |
| `rating` | `REAL` | Nota geral do anúncio. |
| `number_of_reviews` | `INTEGER` | Quantidade de avaliações. |
| `host_listing_count` | `INTEGER` | Quantidade de anúncios do anfitrião no dataset. |
| `multi_listing_host` | `INTEGER` | Indicador de anfitrião com múltiplos anúncios. |

### Tipagem no SQLite

Os tipos da tabela acima são lógicos. Como `listings_clean` é criada por `CREATE TABLE AS SELECT`, algumas colunas não possuem tipo declarado no esquema. `PRAGMA table_info` registra `REAL` para `price` e `rating`, `INT` para `number_of_reviews` e nenhum tipo declarado para as demais colunas.

A verificação numérica utiliza `TYPEOF()` para examinar as classes de armazenamento dos valores. Preços e notas admitem `NULL`; as três colunas inteiras são validadas como `integer` para esta coleta.

## 5. Validação das transformações

### Reconciliação da base

| Indicador | Antes | Depois |
|---|---:|---:|
| Registros | 44.080 | 44.080 |
| Colunas | 90 | 7 |
| Preços preenchidos | 42.541 | 42.541 |
| Preços ausentes | 1.539 | 1.539 |
| Notas preenchidas | 38.270 | 38.270 |
| Notas ausentes | 5.810 | 5.810 |
| Registros excluídos | — | 0 |

### Verificações de qualidade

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

A conferência adicional de 2026-12-01, realizada no encerramento da T4, retornou:

| Verificação | Resultado |
|---|---:|
| Tipos de acomodação ausentes | 0 |
| Bairros ausentes | 0 |
| Notas preenchidas fora do intervalo de 1 a 5 | 0 |
| Indicadores multi-host nulos ou fora do domínio binário | 0 |
| Integridade do SQLite (`PRAGMA quick_check`) | OK |

Esses testes avaliam a estrutura e os domínios definidos para a análise, não a exatidão das informações fornecidas pela fonte.

## 6. Privacidade e rastreabilidade

A base analítica não contém os identificadores originais de anúncios e anfitriões, nomes, URLs, biografias ou coordenadas. `host_id` é utilizado no processamento local para derivar a classificação e não integra a saída.

Os dados brutos são mantidos localmente e não são versionados no Git. A origem, as datas e os hashes de referência estão em [Fontes dos dados](fontes.md).

A remoção desses atributos reduz a exposição de informações desnecessárias, mas não constitui uma garantia formal de anonimização.

## 7. Exportação da base analítica

O script [`export_data.py`](../scripts/export_data.py) valida as classes de armazenamento numéricas e a dimensionalidade esperada antes de exportar `listings_clean`.

| Propriedade | Valor |
|---|---|
| Arquivo | `data/processed/listings_clean.csv` |
| Formato | CSV |
| Codificação | UTF-8 com BOM (`utf-8-sig`) |
| Registros | 44.080 |
| Colunas | 7 |
| Cabeçalho | Presente |

### Correspondência SQLite–CSV

Em 2026-12-01, os valores exportados foram comparados com a tabela analítica, considerando a representação textual de cada registro e sua multiplicidade, sem depender da ordem das linhas.

| Indicador | Resultado |
|---|---|
| Cabeçalhos iguais | Sim |
| Registros no SQLite | 44.080 |
| Registros no CSV | 44.080 |
| Registros ausentes no CSV | 0 |
| Registros excedentes no CSV | 0 |
| Correspondência integral dos registros | Confirmada |

A verificação confirma a correspondência integral entre a tabela SQLite e o CSV exportado, incluindo a multiplicidade dos registros. O pipeline automatizado foi executado com novos arquivos de saída, preservando os resultados das sete consultas SQL utilizadas na validação de regressão.

## 8. Conclusão

A tabela analítica preserva todos os 44.080 anúncios e reduz a quantidade de atributos de 90 para 7 (92,22%). O CSV exportado é a entrada do Power BI, conforme descrito na [Tarefa 3 — Análise de negócio](03_analise_de_negocio.md).

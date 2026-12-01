# Tarefa 1 — Carga e perfil dos dados

## 1. Objetivo

Conhecer a base de anúncios do Airbnb em São Paulo antes de definir as regras de limpeza. O perfilamento identifica a granularidade, os atributos necessários para a análise e os problemas que podem interferir nos cálculos.

O processamento e a validação são feitos em SQL no SQLite; o Power BI é utilizado para a análise e a visualização.

## 2. Perguntas de negócio

- **P1:** Qual é a quantidade de anúncios por tipo de acomodação e qual é a participação percentual de cada categoria?
- **P2:** Qual é o preço médio dos anúncios por bairro, considerando apenas bairros com pelo menos 30 anúncios? Quais são os dez bairros mais caros e os dez mais baratos?
- **P3:** Quais são os dez bairros com maior quantidade de anúncios e qual é a participação percentual de cada um em relação ao total?
- **P4:** Qual é o percentual de anúncios que pertencem a anfitriões com mais de um anúncio?
- **P5:** Qual é a nota média por tipo de acomodação, excluindo anúncios sem avaliações? Quantos anúncios foram excluídos desse cálculo?

## 3. Descrição do dataset

| Propriedade | Valor |
|---|---|
| Fonte | Inside Airbnb |
| Localidade | São Paulo, Brasil |
| Arquivo de origem | `data/raw/listings.csv` |
| Formato | CSV |
| Codificação | UTF-8 |
| Data de referência do dataset | 2026-09-14 |
| Intervalo efetivo de coleta | 2026-09-16 a 2026-09-19 |
| Registros | 44.080 |
| Colunas | 90 |
| Granularidade | Um registro por anúncio |
| Identificador original | `id` |
| Tabela de destino | `listings_raw` |

O script [`import_data.py`](../scripts/import_data.py) importa o CSV para o SQLite. Os 90 atributos são declarados como `TEXT` para preservar a representação original dos valores antes das conversões.

A origem, as datas de coleta, a licença informada e os hashes dos arquivos estão registrados em [Fontes dos dados](fontes.md).

## 4. Validação independente

A dimensionalidade foi conferida pela leitura do CSV com Python e por consultas à tabela `listings_raw`.

| Indicador | Python | SQLite | Diferença |
|---|---:|---:|---:|
| Registros | 44.080 | 44.080 | 0 |
| Colunas | 90 | 90 | 0 |

Os hashes SHA-256 dos arquivos de origem também foram comparados antes e depois da migração. Os valores de referência estão em [`fontes.md`](fontes.md).

### Validação dos identificadores

| Indicador | Resultado |
|---|---:|
| Total de registros | 44.080 |
| IDs distintos | 44.080 |
| IDs ausentes | 0 |
| IDs duplicados | 0 |

A unicidade de `id` sustenta a granularidade de um registro por anúncio. As consultas utilizadas nesta etapa estão em [`00_data_profiling.sql`](../sql/00_data_profiling.sql).

## 5. Seleção de atributos

Dos 90 atributos originais, foram selecionados dez para análise, investigação e rastreabilidade.

| Coluna | Justificativa | Aplicação |
|---|---|---|
| `id` | Verificar a unicidade dos anúncios. | Validação de P1 a P5 |
| `room_type` | Classificar os tipos de acomodação. | P1 e P5 |
| `price` | Calcular o preço médio anunciado. | P2 |
| `neighbourhood_cleansed` | Agrupar os anúncios por bairro conforme a fonte. | P2 e P3 |
| `host_id` | Identificar anúncios associados ao mesmo anfitrião. | P4 |
| `review_scores_rating` | Obter a nota geral de cada anúncio. | P5 |
| `number_of_reviews` | Identificar anúncios com avaliações. | P5 |
| `calculated_host_listings_count` | Consultar a contagem de anúncios por anfitrião informada pela fonte. | Atributo auxiliar de P4 |
| `last_scraped` | Identificar as datas efetivas de coleta. | Rastreabilidade |
| `price_quote_price_per_night` | Investigar informações auxiliares sobre os preços. | Atributo auxiliar de P2 |

Os atributos auxiliares não substituem os cálculos definidos para as perguntas de negócio. A classificação de anfitriões será calculada a partir de `host_id`, e a média de preços utilizará `price`. Os identificadores originais serão mantidos apenas no processamento local.

## 6. Problemas e limitações de qualidade

| Código | Problema | Registros afetados | Percentual |
|---|---|---:|---:|
| PQ-01 | Preços ausentes | 1.539 | 3,49% |
| PQ-02 | Notas gerais ausentes | 5.810 | 13,18% |
| PQ-03 | Preços armazenados como texto com prefixo monetário | 42.541 | 96,51% |

Os percentuais têm como denominador os 44.080 anúncios. Um registro pode apresentar mais de um problema.

### PQ-01 — Preços ausentes

Há 42.541 anúncios com preço preenchido e 1.539 sem preço. Estes últimos não podem compor a média de preços, mas continuam úteis para as demais análises.

### PQ-02 — Notas gerais ausentes

Há 38.270 notas preenchidas e 5.810 ausentes. Uma nota ausente não deve ser tratada como zero: pode corresponder a um anúncio ainda não avaliado. A elegibilidade para o cálculo da nota média também depende da quantidade de avaliações e do intervalo válido das notas.

### PQ-03 — Formatação monetária textual

Todos os 42.541 preços preenchidos apresentam o prefixo `$`. É necessário remover a formatação e converter os valores para um tipo numérico. A presença desse símbolo, por si só, não identifica a moeda nem garante que os valores sejam válidos.

## 7. Conclusão

A ingestão preservou os 44.080 registros e os 90 atributos. O perfilamento identificou dez atributos relevantes e três problemas de qualidade quantificados, sem alterar ou excluir registros da base original.

As regras de tratamento e a preparação da tabela analítica estão documentadas na [Tarefa 2 — Limpeza e preparação dos dados](02_limpeza_dos_dados.md).

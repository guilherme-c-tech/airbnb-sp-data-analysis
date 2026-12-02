
# Fontes dos dados

## 1. Identificação da fonte

- **Fonte:** Inside Airbnb.
- **Página oficial:** https://insideairbnb.com/get-the-data/
- **Licença informada pela fonte:** CC BY 4.0.
- **Crédito:** Inside Airbnb (insideairbnb.com).
- **Localidade:** São Paulo, Brasil.
- **Data de referência do dataset:** 2026-09-14.
- **Intervalo efetivo de coleta:** 2026-09-16 a 2026-09-19.

## Licença e redistribuição

Os dados originais foram disponibilizados pelo Inside Airbnb
sob a licença Creative Commons Attribution 4.0 International
(CC BY 4.0).

O conjunto de dados tratado disponibilizado neste repositório
é derivado da coleta de São Paulo de setembro de 2026.

As modificações incluem seleção de atributos, limpeza,
conversão de tipos, remoção de identificadores diretos
e criação de atributos derivados.

- Fonte: https://insideairbnb.com/get-the-data/
- Licença: https://creativecommons.org/licenses/by/4.0/

Este projeto é independente e não possui vínculo oficial
com o Airbnb ou o Inside Airbnb.

## 2. Características do dataset

| Propriedade | Valor |
|---|---|
| Arquivo original | `data/raw/listings.csv.gz` |
| Arquivo descompactado | `data/raw/listings.csv` |
| Formato | CSV |
| Codificação | UTF-8 |
| Registros | 44.080 |
| Colunas | 90 |
| Granularidade | Um registro por anúncio |
| Identificador original | `id` |

A base representa uma coleta pontual dos anúncios disponibilizados pelo Inside Airbnb para São Paulo.

## 3. Período de coleta

As datas efetivas de coleta foram verificadas por meio do atributo `last_scraped`, presente na tabela `listings_raw`.

| Data de coleta | Registros |
|---|---:|
| 2026-09-16 | 25.128 |
| 2026-09-17 | 18.929 |
| 2026-09-19 | 23 |
| **Total** | **44.080** |

Consulta utilizada para verificar a distribuição temporal dos registros:

```sql
SELECT
    last_scraped,
    COUNT(*) AS total_records
FROM listings_raw
GROUP BY last_scraped
ORDER BY last_scraped;
```

A data de referência do dataset não corresponde necessariamente à data efetiva de coleta de cada anúncio.

Embora os registros apresentem três datas distintas de coleta, a base constitui um único recorte temporal, não uma série histórica.

## 4. Verificação de integridade

A integridade dos arquivos de origem foi verificada utilizando o algoritmo SHA-256.

### Arquivo compactado

`data/raw/listings.csv.gz`

```text
37890e60aef92a54744ae6bb499568f428b75ed45b64fb8daae2cbaa9546c94b
```

### Arquivo descompactado

`data/raw/listings.csv`

```text
cdacfe3afc5c687a67f8084cf2d585113f3c811406d8e0491e0b5fb22ee43af8
```

## 5. Escopo e utilização

O projeto utiliza exclusivamente o dataset de anúncios do Airbnb em São Paulo. Os datasets de calendário, avaliações individuais e informações geográficas não fazem parte da análise.

Os dados brutos são mantidos localmente e não são versionados no repositório. A preparação da base analítica segue o princípio de minimização de dados, removendo identificadores originais e atributos pessoais desnecessários.

Os preços analisados representam valores anunciados por diária, não necessariamente valores efetivamente pagos pelos hóspedes.

## 6. Documentação relacionada

- [Carga e perfil dos dados](01_perfil_dos_dados.md)
- [Limpeza e preparação dos dados](02_limpeza_dos_dados.md)
- [Análise de negócio](03_analise_de_negocio.md)
- [Dashboard e validação funcional](04_dashboard.md)

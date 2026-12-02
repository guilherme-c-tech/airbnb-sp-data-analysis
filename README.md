# Airbnb in São Paulo

<p align="center"><img src="assets/shared/banner.svg" alt="Airbnb · São Paulo · 2026-09" width="760"></p>

<p align="center"><a href="README.md"><img src="assets/shared/language-en-selected.svg" alt="English — current language" width="134" height="38"></a>&nbsp;<a href="README.pt-BR.md"><img src="assets/shared/language-pt-br-link.svg" alt="Português (Brasil)" width="134" height="38"></a></p>

This end-to-end data analytics and business intelligence case study examines where São Paulo’s short-term rental supply is concentrated and how advertised nightly rates vary across neighbourhoods. It connects an automated pipeline for 44,080 Inside Airbnb listings from September 2026 with SQL analysis and an interactive Power BI report on prices, accommodation types, host portfolios and review scores.

![44,080 listings across 96 neighbourhoods. Average advertised nightly rate of R$434.33 and mean review score of 4.78/5.](assets/en/metrics.svg)

## Power BI report

Developed in Brazilian Portuguese, the interactive Power BI report uses filters and DAX measures to explore supply by neighbourhood and accommodation type. A dedicated methodology page explains the eligibility criteria and which filters affect each ranking.

[![Overview of the original report in Brazilian Portuguese](assets/dashboard-overview.png)](dashboard/airbnb-sp-report.pdf)

[Open full report (PDF, Brazilian Portuguese)](dashboard/airbnb-sp-report.pdf) · [Download Power BI file (PBIX)](dashboard/airbnb-sp-analysis.pbix) · [Explore the processed data (CSV)](data/processed/listings_clean.csv)

## Five market findings

### Accommodation and price

Entire homes and apartments account for more than six in seven listings, dominating the citywide accommodation mix. Among eligible neighbourhoods, the mean advertised rate in Morumbi is about 4.3 times the mean in Cachoeirinha.

<img src="assets/en/key-findings/01-room-type.svg" alt="Entire homes and apartments account for 86.37% of listings." width="400">
<img src="assets/en/key-findings/02-price.svg" alt="Morumbi has the highest eligible mean at R$1,031.91 and Cachoeirinha the lowest at R$239.33." width="400">

### Concentration by neighbourhood and host

Just ten of the 96 neighbourhoods account for two-thirds of all listings. Concentration also shows up at the host level: nearly three in four listings are associated with hosts with multiple listings in this snapshot.

<img src="assets/en/key-findings/03-neighbourhoods.svg" alt="Ten neighbourhoods account for 66.79% of supply. Itaim Bibi leads with 4,671 listings." width="400">
<img src="assets/en/key-findings/04-hosts.svg" alt="74.10% of listings are associated with hosts with multiple listings in the dataset." width="400">

### Review scores by accommodation type

The rounded category means span just 0.06 points. The hotel-room mean draws on 42 eligible listings, compared with 33,799 for entire homes and apartments, so similar averages can represent very different sample sizes.

<img src="assets/en/key-findings/05-review-scores.svg" alt="Mean scores range from 4.72 to 4.78 out of 5 across accommodation types." width="400">

## Architecture and data quality

<picture>
  <source media="(max-width: 700px)" srcset="assets/en/data-pipeline-mobile.svg">
  <img src="assets/en/data-pipeline.svg" alt="Inside Airbnb, SQLite ingestion, SQL transformation, CSV export and Power BI. The Power BI report imports the public CSV from GitHub.">
</picture>

Python orchestrates ingestion, SQL transformations in SQLite, quality checks and CSV export. Ingestion validates a staging table before replacing the raw table within the same transaction. The export reconciles every row with SQLite, including repeated rows. Regression checks confirmed that all seven SQL queries returned the same results after refactoring.

Power Query imports the [public CSV](data/processed/listings_clean.csv) from GitHub through an anonymous Web connection. The analytical dataset omits direct identifiers. The Power BI semantic model groups 27 DAX measures by purpose, including indicators, rankings and dynamic report labels.

![44,080 rows retained and 90 fields reduced to seven. SQLite–CSV reconciliation, seven matching regression queries and 28 matching SQL–BI comparisons.](assets/en/data-quality.svg)

## Scope and limitations

The snapshot describes advertised supply. Bookings, occupancy, revenue and profitability are outside its scope. Price rankings require at least 30 listings per neighbourhood and an available mean price. Price averages exclude 1,539 listings with missing prices.

Host-profile percentages describe the share of listings in each group. Review-score averages give equal weight to each of the 38,270 listings with at least one review and a valid score from 1 to 5. Comparisons between categories are descriptive.

## Reproduce the analysis

1. Clone the repository and open its root directory.
2. Obtain the September 2026 São Paulo snapshot from [Inside Airbnb](https://insideairbnb.com/get-the-data/). Extract `listings.csv.gz` to `data/raw/listings.csv`. Archived snapshots may require a data request.
3. Run the pipeline with Python 3.

```bash
python scripts/run_pipeline.py
```

On Windows, you can also use `py scripts/run_pipeline.py`. The command creates the local SQLite database and exports `data/processed/listings_clean.csv`. Run the [business queries](sql/03_business_analysis.sql) and [dashboard validation](sql/04_dashboard_validation.sql) against this database.

## Technical documentation

The technical notes are in Brazilian Portuguese.

- [Data profiling](docs/01_perfil_dos_dados.md)
- [Cleaning and validation](docs/02_limpeza_dos_dados.md)
- [Business questions, SQL and DAX](docs/03_analise_de_negocio.md)
- [Report design and validation](docs/04_dashboard.md) · [Methodology page](assets/dashboard-methodology.png)

## Source and attribution

Data from [Inside Airbnb](https://insideairbnb.com/get-the-data/), collected in São Paulo on 16, 17 and 19 September 2026, under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The distributed CSV contains selected and cleaned fields and derived host metrics. See the [collection dates and checksums](docs/fontes.md) and [source policies](https://insideairbnb.com/data-policies/).

Original project code is licensed under [MIT](LICENSE); the distributed dataset is covered by [CC BY 4.0](DATA_LICENSE.md).

Independent portfolio project with no affiliation with or endorsement from Airbnb or Inside Airbnb.

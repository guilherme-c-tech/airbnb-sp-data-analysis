# Airbnb em São Paulo

<p align="center"><img src="assets/shared/banner.svg" alt="Airbnb · São Paulo · 2026-09" width="760"></p>

<p align="center"><a href="README.md"><img src="assets/shared/language-en-link.svg" alt="English" width="134" height="38"></a>&nbsp;<a href="README.pt-BR.md"><img src="assets/shared/language-pt-br-selected.svg" alt="Português (Brasil) — idioma atual" width="134" height="38"></a></p>

Este estudo de caso de análise de dados e business intelligence investiga onde se concentra a oferta de hospedagem de curta duração em São Paulo e como a diária anunciada varia entre bairros. A análise cobre o processo de ponta a ponta: um pipeline automatizado prepara 44.080 anúncios da coleta de setembro de 2026 do Inside Airbnb, e as consultas SQL e o relatório interativo em Power BI permitem comparar preços, acomodações, perfis de anfitrião e avaliações.

![44.080 anúncios em 96 bairros. Diária média anunciada de R$ 434,33 e nota média de 4,78/5.](assets/pt-br/metrics.svg)

## Relatório Power BI

Desenvolvido em português brasileiro, o relatório interativo usa filtros e medidas DAX para explorar a oferta por bairro e tipo de acomodação. A página de metodologia explica os critérios de elegibilidade e quais filtros afetam cada ranking.

[![Visão geral do relatório original](assets/dashboard-overview.png)](dashboard/airbnb-sp-report.pdf)

[Abrir relatório completo (PDF)](dashboard/airbnb-sp-report.pdf) · [Baixar arquivo Power BI (PBIX)](dashboard/airbnb-sp-analysis.pbix) · [Explorar dados tratados (CSV)](data/processed/listings_clean.csv)

## Principais resultados

### Acomodação e preço

Mais de seis em cada sete anúncios são de imóveis inteiros, o que caracteriza o predomínio desse tipo de acomodação na oferta municipal. Entre os bairros elegíveis, a diária média anunciada no Morumbi é cerca de 4,3 vezes a da Cachoeirinha.

<img src="assets/pt-br/key-findings/01-room-type.svg" alt="Espaços inteiros representam 86,37% da oferta." width="400">
<img src="assets/pt-br/key-findings/02-price.svg" alt="Morumbi tem a maior média elegível, R$ 1.031,91, e Cachoeirinha a menor, R$ 239,33." width="400">

### Concentração por bairro e por anfitrião

Apenas dez dos 96 bairros reúnem dois terços dos anúncios. A oferta também se concentra por perfil de anfitrião: quase três em cada quatro anúncios estão associados a anfitriões com mais de um anúncio na coleta.

<img src="assets/pt-br/key-findings/03-neighbourhoods.svg" alt="Dez bairros concentram 66,79% da oferta. Itaim Bibi lidera com 4.671 anúncios." width="400">
<img src="assets/pt-br/key-findings/04-hosts.svg" alt="74,10% dos anúncios pertencem a anfitriões com vários anúncios na base." width="400">

### Avaliações por acomodação

A diferença entre a maior e a menor nota média, após arredondamento, é de apenas 0,06 ponto. O cálculo considera 42 anúncios elegíveis de quartos de hotel e 33.799 de espaços inteiros. Assim, médias próximas representam grupos de tamanhos bastante diferentes.

<img src="assets/pt-br/key-findings/05-review-scores.svg" alt="As médias por acomodação variam de 4,72 a 4,78 em uma escala de 1 a 5." width="400">

## Arquitetura e qualidade dos dados

<picture>
  <source media="(max-width: 700px)" srcset="assets/pt-br/data-pipeline-mobile.svg">
  <img src="assets/pt-br/data-pipeline.svg" alt="Inside Airbnb, ingestão em SQLite, transformação SQL, exportação de CSV e Power BI. O Power BI importa o CSV público do GitHub.">
</picture>

O pipeline em Python automatiza a ingestão, a transformação em SQL no SQLite, as verificações de qualidade e a exportação do CSV. Na ingestão, a tabela intermediária é validada antes de substituir a tabela bruta, dentro da mesma transação. Na exportação, a reconciliação confere cada linha com o SQLite, inclusive as repetições. A verificação de regressão confirmou os mesmos resultados nas sete consultas SQL após a refatoração.

O Power Query importa o [CSV público](data/processed/listings_clean.csv) do GitHub por uma conexão Web com autenticação anônima. A base analítica exclui identificadores diretos. O modelo semântico do Power BI organiza 27 medidas DAX por finalidade, incluindo indicadores, rankings e rótulos dinâmicos do relatório.

![44.080 linhas preservadas, de 90 para 7 campos. Reconciliação SQLite–CSV, 7 consultas de regressão e 28 comparações SQL–BI coincidentes.](assets/pt-br/data-quality.svg)

## Escopo e limitações

A coleta descreve a oferta anunciada. Reservas, ocupação, receita e rentabilidade ficam fora do seu alcance. O ranking de preços exige pelo menos 30 anúncios por bairro e uma média disponível. As médias de preço excluem 1.539 anúncios sem preço.

Os percentuais por perfil de anfitrião expressam a parcela de anúncios de cada grupo. A nota média atribui o mesmo peso a cada um dos 38.270 anúncios com ao menos uma avaliação e nota válida de 1 a 5. A comparação entre categorias é descritiva.

## Reproduzir a análise

1. Clone o repositório e abra a pasta raiz.
2. Obtenha a coleta de setembro de 2026 de São Paulo no [Inside Airbnb](https://insideairbnb.com/get-the-data/). Descompacte `listings.csv.gz` para obter `data/raw/listings.csv`. Coletas arquivadas podem exigir solicitação.
3. Execute o pipeline com Python 3.

```bash
python scripts/run_pipeline.py
```

No Windows, também é possível usar `py scripts/run_pipeline.py`. O comando cria o banco SQLite local e exporta `data/processed/listings_clean.csv`. Execute as [consultas de negócio](sql/03_business_analysis.sql) e a [validação do dashboard](sql/04_dashboard_validation.sql) nesse banco.

## Documentação técnica

Os documentos técnicos estão em português brasileiro.

- [Perfil dos dados](docs/01_perfil_dos_dados.md)
- [Limpeza e validação](docs/02_limpeza_dos_dados.md)
- [Perguntas de negócio, SQL e DAX](docs/03_analise_de_negocio.md)
- [Design e validação do relatório](docs/04_dashboard.md) · [Página de metodologia](assets/dashboard-methodology.png)

## Fonte e atribuição

Dados do [Inside Airbnb](https://insideairbnb.com/get-the-data/), coletados em São Paulo em 16, 17 e 19 de setembro de 2026, sob [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). O CSV distribuído contém campos selecionados e tratados e métricas derivadas de anfitriões. Consulte as [datas e hashes de integridade (SHA-256)](docs/fontes.md) e as [políticas da fonte](https://insideairbnb.com/data-policies/).

O código original do projeto está sob a licença [MIT](LICENSE); a base distribuída está sob [CC BY 4.0](DATA_LICENSE.md).

Projeto de portfólio independente, sem afiliação ou endosso do Airbnb ou do Inside Airbnb.

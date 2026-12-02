# Tarefa 4 — Dashboard e validação funcional

## 1. Objetivo

Consolidar as cinco perguntas da [Tarefa 3](03_analise_de_negocio.md) em um relatório interativo no Power BI. A primeira página apresenta os resultados; a segunda explica a origem, o tratamento e as limitações dos dados.

## 2. Estrutura do relatório

### Página 1 — Visão geral

![Dashboard de análise de mercado do Airbnb em São Paulo](../assets/dashboard-overview.png)

A página reúne quatro indicadores gerais: total de anúncios (44.080), preço médio anunciado (R$ 434,33), total de bairros (96) e nota média dos anúncios elegíveis (4,78/5). Os valores correspondem ao estado inicial, sem filtros.

| Pergunta | Visual | Métrica e apresentação |
|---|---|---|
| P1 — Tipos de acomodação | Barras horizontais | Quantidade e participação percentual por tipo nos rótulos. |
| P2 — Preços por bairro | Dois gráficos de barras horizontais | Dez maiores e dez menores preços médios entre bairros elegíveis; escala horizontal compartilhada e dinâmica. |
| P3 — Concentração geográfica | Barras horizontais | Dez bairros com maior quantidade de anúncios, com participação sobre a oferta municipal no recorte de acomodação. |
| P4 — Perfil dos anfitriões | Rosca | Quantidades por classificação e percentual de anúncios de anfitriões com múltiplos anúncios no centro. |
| P5 — Avaliações | Colunas | Nota média por tipo de acomodação e quantidade de anúncios excluídos no subtítulo dinâmico. |

### Decisões de visualização

Os títulos acompanham os filtros e os rankings destacam a primeira posição. Os dois gráficos de preço partem de zero e compartilham o limite superior para permitir comparação direta. O eixo de avaliações tem margem acima de cinco apenas para acomodar os rótulos; as notas continuam limitadas a cinco. Na rosca, as cores são vinculadas à categoria do anfitrião, não à posição da fatia.

### Página 2 — Metodologia e limitações

![Metodologia, pipeline, decisões e limitações](../assets/dashboard-methodology.png)

O pipeline mostrado na página segue o fluxo real: Inside Airbnb → ingestão do CSV local com Python → transformação e validação no SQLite → exportação do CSV tratado → Power BI. Os quatro blocos explicam a qualidade dos dados, as decisões analíticas, as limitações e o funcionamento dos filtros.

O relatório completo também está disponível em [PDF](../dashboard/airbnb-sp-report.pdf).

## 3. Contexto de filtro e regras de negócio

| Visual | Tipo de acomodação | Bairros |
|---|---|---|
| Quatro indicadores | Filtra | Filtra |
| P2 — Dois rankings de preços | Filtra | Não filtra |
| P3 — Ranking de quantidade | Filtra | Não filtra |
| P1 — Tipos de acomodação | Filtra | Filtra |
| P4 — Perfil dos anfitriões | Filtra | Filtra |
| P5 — Avaliações | Filtra | Filtra |

O filtro de bairros não restringe os três rankings geográficos, preservando a comparação municipal. As três exceções estão presentes na definição do PBIX. O segmentador de bairros possui pesquisa e permite a seleção combinada com o segmentador de acomodação.

- **P1:** o denominador remove o filtro de `room_type`, mantendo o recorte geográfico. Assim, selecionar apenas `Private room` não converte sua participação municipal em 100%.
- **P2:** o limite de 30 anúncios é avaliado no recorte de acomodação selecionado; a média utiliza somente preços preenchidos. Esse limite não garante 30 preços válidos.
- **P3:** o denominador considera todos os bairros da cidade no recorte de acomodação, não apenas os dez exibidos.
- **P4:** a classificação de cada anúncio é fixa, calculada a partir da quantidade de anúncios do anfitrião na base municipal; os filtros modificam a população analisada, não a classificação.
- **P5:** são elegíveis os anúncios com `number_of_reviews > 0` e `rating` entre 1 e 5. A média é não ponderada por quantidade de avaliações.

## 4. Correções e refinamentos

| Ocorrência | Correção |
|---|---|
| Empate na décima posição da P3 para `Private room` (Butanta e Perdizes, 211 anúncios cada) | Substituição do filtro Top N nativo pela medida `Total Anúncios Top 10`, com desempate pelo nome do bairro em ordem crescente. |
| Cores da rosca inconsistentes sob filtros | Regras de formatação por categoria de anfitrião. |
| Percentual central truncado | Ajuste de tipografia e espaço da rosca. |
| Percentuais de P1/P3 disponíveis inicialmente apenas nas dicas de ferramenta | Inclusão dos percentuais nos rótulos, entre parênteses; ajuste dinâmico dos limites dos eixos para acomodá-los. |
| Dificuldade de localizar bairros | Habilitação de pesquisa no segmentador nativo. |

### Desempate do ranking da P3

No recorte `Private room`, o Top N nativo retornava onze bairros porque Butanta e Perdizes tinham 211 anúncios cada. A medida abaixo resolve o empate pelo nome do bairro, mantendo Butanta na décima posição nesse cenário:

```dax
Total Anúncios Top 10 =
VAR BairrosElegiveis =
    FILTER(
        ALLSELECTED(listings_clean[neighbourhood]),
        NOT ISBLANK(listings_clean[neighbourhood])
            && [Total Anúncios] > 0
    )
VAR Ranking =
    TOPN(
        10, BairrosElegiveis,
        [Total Anúncios], DESC,
        listings_clean[neighbourhood], ASC
    )
RETURN
    IF(
        CONTAINS(
            Ranking,
            listings_clean[neighbourhood],
            SELECTEDVALUE(listings_clean[neighbourhood])
        ),
        [Total Anúncios],
        BLANK()
    )
```

O gráfico utiliza a medida no eixo X e um filtro de visual que exclui valores em branco. O limite é de dez bairros, ou menos caso não existam dez bairros elegíveis.

As medidas de apresentação controlam títulos, cores, limites dos eixos e o subtítulo de avaliações. Títulos percentuais usam uma casa decimal; rótulos usam duas. Os cálculos analíticos estão na [Tarefa 3](03_analise_de_negocio.md).

### Ajustes nas dicas de ferramenta

A primeira exportação do PBIX revelou uma medida incorreta no tooltip da P1 e a ausência de medidas complementares na P5. Na versão reexportada, a P1 utiliza `[% Anúncios por Tipo]`, e a P5 inclui `[Anúncios Elegíveis]` e `[Anúncios Excluídos]`. A configuração desses campos foi conferida na definição do arquivo atualizado, sem necessidade de alterar as evidências estáticas.

## 5. Testes funcionais

Os testes manuais abaixo foram realizados no relatório, com resultados registrados por capturas e confirmações do autor em 2026-12-01. Não são testes automatizados.

| Cenário | Comportamento verificado |
|---|---|
| Sem filtros | Resultados gerais restaurados e rótulos legíveis. |
| Private room | Indicadores e rankings recalculados; desempate da P3 corrigido. |
| Itaim Bibi | Indicadores e gráficos inferiores filtrados; rankings municipais preservados. |
| Private room + Itaim Bibi | Contexto combinado aplicado aos visuais correspondentes. |
| Private room + Shared room | Seleção múltipla de categorias. |
| Itaim Bibi + Pinheiros | Seleção múltipla de bairros. |
| Hotel room | Comportamento dos rankings diante de poucos anúncios. |
| Ausência de avaliações e de registros | Conferência geral relatada pelo autor; combinações exatas e resultados individuais não registrados. |
| Interações entre gráficos | Validadas, incluindo a utilização combinada dos segmentadores de bairro e acomodação. |
| Regressão | Cores da rosca, percentual central, rótulos, pesquisa, desempate e restauração de filtros. |

## 6. Validação independente em SQLite

A consulta [`04_dashboard_validation.sql`](../sql/04_dashboard_validation.sql) compara quatro recortes de `listings_clean` com os indicadores do Power BI. Os resultados foram reproduzidos em 2026-12-01.

| Cenário | Anúncios | Bairros | Preço médio (R$) | Nota média | Anúncios multi-host | Multi-host (%) | Excluídos |
|---|---:|---:|---:|---:|---:|---:|---:|
| Geral | 44.080 | 96 | 434,33 | 4,78 | 32.664 | 74,10 | 5.810 |
| Private room | 5.659 | 94 | 278,80 | 4,78 | 3.922 | 69,31 | 1.415 |
| Itaim Bibi | 4.671 | 1 | 525,35 | 4,77 | 3.769 | 80,69 | 535 |
| Private room + Itaim Bibi | 439 | 1 | 284,88 | 4,73 | 352 | 80,18 | 58 |

As 28 comparações coincidiram na precisão exibida (sete indicadores em quatro cenários). A consulta não valida todas as posições dos rankings sob todos os filtros possíveis; os rankings e resultados por categoria no estado inicial foram conferidos na T3.

## 7. Artefatos e disponibilização

| Arquivo | Finalidade |
|---|---|
| [airbnb-sp-report.pdf](../dashboard/airbnb-sp-report.pdf) | Relatório estático de duas páginas. |
| `dashboard/airbnb-sp-analysis.pbix` | Arquivo editável exportado pelo Power BI. |
| [dashboard-overview.png](../assets/dashboard-overview.png) | Imagem da página principal. |
| [dashboard-methodology.png](../assets/dashboard-methodology.png) | Imagem da página de metodologia. |

As imagens foram renderizadas diretamente do PDF, com resolução de 2880 × 1635 pixels e compressão sem perdas. A verificação de integridade dos dois PNGs foi aprovada; os arquivos contêm apenas os blocos essenciais `IHDR`, `IDAT` e `IEND`. O PDF e as imagens são registros estáticos, não substitutos do relatório interativo.

### Inspeção do PBIX

O arquivo atualizado possui 1.122.669 bytes e o SHA-256 corresponde ao registrado na auditoria local. A integridade do pacote ZIP interno foi verificada. A definição do relatório contém duas páginas de 1920 × 1080, quatro indicadores, seis gráficos e dois segmentadores nativos. Não foram identificados visuais personalizados entre os gráficos inspecionados.

A configuração final da P3 e os tooltips corrigidos de P1 e P5 estão presentes. O pacote contém um componente `DataModel`, além de referências ao relatório e ao modelo de origem. A presença desse componente não comprova a portabilidade nem permite concluir que todo o modelo contém apenas os dados tratados.

Antes da publicação do PBIX, é necessário revisar as consultas e fontes de dados, verificar o conteúdo do modelo e testar sua abertura sem depender da conta institucional. A inspeção estrutural não executou medidas DAX nem examinou integralmente o modelo comprimido.

### Limitações

Os resultados descrevem a oferta de anúncios em uma coleta pontual. Preços anunciados não equivalem a valores pagos, reservas, demanda ou faturamento. As limitações analíticas estão detalhadas na [Tarefa 3](03_analise_de_negocio.md), e a rastreabilidade da coleta está em [Fontes dos dados](fontes.md). Este é um projeto independente, sem afiliação oficial com o Airbnb.

## 8. Conclusão

As duas páginas do relatório foram concluídas, as evidências estáticas foram exportadas e os sete indicadores conferidos coincidem nos quatro cenários SQL. As interações entre os segmentadores e a persistência das configurações foram verificadas. O pipeline automatizado incorpora validações de qualidade, reconciliação dos dados e verificações de regressão. O modelo semântico utiliza o CSV público do GitHub como fonte de dados, com autenticação anônima. O PBIX final passou por auditoria estrutural; sua portabilidade em outro ambiente Power BI não foi testada.
# Tarefa 3 — Análise de negócio

## Planejamento analítico

### Pergunta 1 — Distribuição dos tipos de quarto

- **Métrica:** quantidade e percentual de anúncios.
- **Dimensão e filtros:** tipo de quarto, considerando inicialmente todos os anúncios.
- **Medida:** contar os anúncios de cada categoria e dividir pelo total de anúncios.
- **Visual:** gráfico de barras horizontais com quantidade e participação percentual.

### Pergunta 2 — Preço médio por bairro

- **Métrica:** preço médio dos anúncios.
- **Dimensão e filtros:** bairros com pelo menos 30 anúncios e preço médio disponível, destacando os dez mais caros e os dez mais baratos.
- **Medida:** somar os preços válidos de cada bairro e dividir pela quantidade de anúncios com preço preenchido.
- **Visual:** dois gráficos de barras horizontais, representando os bairros mais caros e os mais baratos.

### Pergunta 3 — Bairros com mais anúncios

- **Métrica:** quantidade e participação percentual de anúncios.
- **Dimensão e filtros:** dez bairros com maior quantidade de anúncios.
- **Medida:** contar os anúncios de cada bairro e dividir pela quantidade total de anúncios, sem restringir o denominador aos dez bairros.
- **Visual:** gráfico de barras horizontais, ordenado pela quantidade de anúncios.

### Pergunta 4 — Concentração de anúncios por anfitrião

- **Métrica:** percentual de anúncios pertencentes a anfitriões com múltiplos anúncios.
- **Dimensão e filtros:** classificação de anfitriões com um ou múltiplos anúncios no dataset de São Paulo.
- **Medida:** dividir a quantidade de anúncios com `multi_listing_host = 1` pela quantidade total de anúncios. A unidade de análise é o anúncio, não o anfitrião.
- **Visual:** gráfico de rosca representando a participação das duas categorias.

### Pergunta 5 — Nota média por tipo de quarto

- **Métrica:** nota média geral e quantidade de anúncios excluídos do cálculo.
- **Dimensão e filtros:** tipo de quarto, considerando na média somente anúncios com mais de zero avaliações e nota válida.
- **Medida:** somar as notas dos anúncios elegíveis e dividir pela quantidade desses anúncios. Contabilizar separadamente os registros excluídos.
- **Visual:** gráfico de colunas para as notas médias e cartão para a quantidade de anúncios excluídos.

## Implementação analítica

A análise foi desenvolvida no Power BI a partir do arquivo `data/processed/listings_clean.csv`, gerado pelo SQLite e exportado pelo script [`export_data.py`](../scripts/export_data.py). A tabela analítica contém 44.080 anúncios e sete atributos, conforme documentado na [Tarefa 2](02_limpeza_dos_dados.md).

Na importação, a conversão de tipos foi realizada com a localidade `en-US` no Power Query para interpretar corretamente os pontos decimais presentes no CSV. Os campos `price` e `rating` foram definidos como números decimais; `number_of_reviews`, `host_listing_count` e `multi_listing_host`, como números inteiros; e os campos categóricos, como texto.

As expressões abaixo documentam a lógica das medidas utilizadas na análise. Os resultados desta etapa correspondem à visualização inicial, sem segmentações adicionais.

### Medida base

```dax
Total Anúncios = COUNTROWS(listings_clean)
```

A unidade de análise é o anúncio. A medida é reutilizada nos cálculos de contagem e participação percentual.

### P1 — Distribuição dos tipos de quarto

```dax
% Anúncios por Tipo =
DIVIDE(
    [Total Anúncios],
    CALCULATE(
        [Total Anúncios],
        REMOVEFILTERS(listings_clean[room_type])
    )
)
```

A medida remove o filtro de tipo de quarto do denominador, preservando o contexto dos demais atributos. O gráfico de barras utiliza `room_type` como dimensão, `[Total Anúncios]` como valor e a participação percentual nas dicas de ferramentas.

| Tipo de acomodação | Anúncios | Participação |
|---|---:|---:|
| Entire home/apt | 38.071 | 86,37% |
| Private room | 5.659 | 12,84% |
| Shared room | 262 | 0,59% |
| Hotel room | 88 | 0,20% |
| **Total** | **44.080** | **100,00%** |

**Conclusão:** as acomodações inteiras representam 86,37% da oferta de anúncios observada na coleta.

### P2 — Preço médio por bairro

```dax
Preço Médio = AVERAGE(listings_clean[price])
```

```dax
Preço Médio Top 10 =
VAR BairrosElegiveis =
    FILTER(
        ALLSELECTED(listings_clean[neighbourhood]),
        [Total Anúncios] >= 30 &&
        NOT ISBLANK([Preço Médio]) &&
        NOT ISBLANK(listings_clean[neighbourhood])
    )
VAR Ranking =
    TOPN(
        10, BairrosElegiveis,
        [Preço Médio], DESC,
        listings_clean[neighbourhood], ASC
    )
RETURN
    IF(
        CONTAINS(
            Ranking,
            listings_clean[neighbourhood],
            SELECTEDVALUE(listings_clean[neighbourhood])
        ),
        [Preço Médio],
        BLANK()
    )
```

```dax
Preço Médio Bottom 10 =
VAR BairrosElegiveis =
    FILTER(
        ALLSELECTED(listings_clean[neighbourhood]),
        [Total Anúncios] >= 30 &&
        NOT ISBLANK([Preço Médio]) &&
        NOT ISBLANK(listings_clean[neighbourhood])
    )
VAR Ranking =
    TOPN(
        10, BairrosElegiveis,
        [Preço Médio], ASC,
        listings_clean[neighbourhood], ASC
    )
RETURN
    IF(
        CONTAINS(
            Ranking,
            listings_clean[neighbourhood],
            SELECTEDVALUE(listings_clean[neighbourhood])
        ),
        [Preço Médio],
        BLANK()
    )
```

O limite de 30 registros considera todos os anúncios do bairro, enquanto a média considera somente os preços preenchidos. Bairros sem preço médio disponível não participam do ranking. O desempate utiliza o nome do bairro em ordem crescente. Os rankings utilizam o valor médio antes do arredondamento.

Foram identificados 69 bairros elegíveis. Os dois gráficos de barras apresentam os dez maiores e os dez menores preços médios anunciados.

**Dez maiores preços médios**

| Posição | Bairro | Anúncios | Preço médio (R$) |
|---:|---|---:|---:|
| 1 | Morumbi | 475 | 1.031,91 |
| 2 | Parelheiros | 50 | 981,29 |
| 3 | Grajau | 44 | 925,80 |
| 4 | Artur Alvim | 42 | 708,96 |
| 5 | Cidade Dutra | 223 | 696,04 |
| 6 | Vila Leopoldina | 76 | 651,12 |
| 7 | Sao Lucas | 51 | 649,40 |
| 8 | Socorro | 144 | 639,13 |
| 9 | Vila Andrade | 240 | 618,74 |
| 10 | Jardim Sao Luis | 74 | 606,02 |

**Dez menores preços médios**

| Posição | Bairro | Anúncios | Preço médio (R$) |
|---:|---|---:|---:|
| 1 | Cachoeirinha | 37 | 239,33 |
| 2 | Casa Verde | 93 | 247,03 |
| 3 | Sapopemba | 32 | 247,76 |
| 4 | Pirituba | 75 | 250,17 |
| 5 | Campo Limpo | 42 | 250,82 |
| 6 | Belem | 326 | 253,18 |
| 7 | Sao Domingos | 44 | 268,17 |
| 8 | Cursino | 142 | 276,91 |
| 9 | Sacoma | 74 | 280,64 |
| 10 | Bom Retiro | 251 | 283,14 |

As contagens de anúncios nas tabelas foram obtidas por SQL; não correspondem necessariamente à quantidade de preços preenchidos.

**Conclusão:** entre os bairros elegíveis, Morumbi apresenta o maior preço médio anunciado (R$ 1.031,91), aproximadamente 4,31 vezes o menor, registrado em Cachoeirinha (R$ 239,33). A comparação não controla diferenças de tipo, capacidade ou características das acomodações.

### P3 — Bairros com mais anúncios

```dax
% Anúncios por Bairro =
DIVIDE(
    [Total Anúncios],
    CALCULATE(
        [Total Anúncios],
        REMOVEFILTERS(listings_clean[neighbourhood])
    )
)
```

O gráfico de barras utiliza um filtro Top N de dez bairros por `[Total Anúncios]`, ordenado por quantidade decrescente. A participação percentual utiliza o total de anúncios da base no contexto dos demais filtros, e não a soma das dez barras exibidas.

| Posição | Bairro | Anúncios | Participação |
|---:|---|---:|---:|
| 1 | Itaim Bibi | 4.671 | 10,60% |
| 2 | Republica | 3.837 | 8,70% |
| 3 | Jardim Paulista | 3.693 | 8,38% |
| 4 | Pinheiros | 3.020 | 6,85% |
| 5 | Moema | 2.971 | 6,74% |
| 6 | Vila Mariana | 2.875 | 6,52% |
| 7 | Bela Vista | 2.482 | 5,63% |
| 8 | Perdizes | 2.132 | 4,84% |
| 9 | Consolacao | 1.887 | 4,28% |
| 10 | Santo Amaro | 1.873 | 4,25% |
| | **Total dos dez bairros** | **29.441** | **66,79%** |

O percentual agregado foi calculado diretamente pela divisão de 29.441 por 44.080, sem somar os percentuais individuais já arredondados.

**Conclusão:** os dez bairros com maior quantidade de anúncios concentram 66,79% da oferta observada. Itaim Bibi lidera com 4.671 anúncios, equivalentes a 10,60% da base.

### P4 — Concentração de anúncios por anfitrião

A classificação foi calculada previamente no SQLite, considerando a quantidade de anúncios de cada anfitrião em todo o dataset de São Paulo.

Coluna calculada utilizada na legenda do gráfico:

```dax
Tipo Anfitrião =
IF(
    listings_clean[multi_listing_host] = 1,
    "Múltiplos anúncios",
    "Anúncio único"
)
```

Na coleta analisada, não existem classificações desconhecidas. A coluna calculada apenas traduz a flag em uma categoria legível.

```dax
Anúncios Multi-Host =
CALCULATE(
    [Total Anúncios],
    listings_clean[multi_listing_host] = 1
)
```

```dax
% Anúncios Multi-Host =
DIVIDE(
    CALCULATE(
        [Total Anúncios],
        REMOVEFILTERS(listings_clean[Tipo Anfitrião]),
        listings_clean[multi_listing_host] = 1
    ),
    CALCULATE(
        [Total Anúncios],
        REMOVEFILTERS(listings_clean[Tipo Anfitrião]),
        REMOVEFILTERS(listings_clean[multi_listing_host])
    )
)
```

A expressão percentual remove os filtros referentes à classificação do anfitrião para evitar que o cálculo fique restrito a uma fatia da rosca. A mesma lógica pode ser expressa reutilizando `[Anúncios Multi-Host]` no numerador e removendo os filtros de classificação antes da sua avaliação. O gráfico utiliza `Tipo Anfitrião` na legenda, `[Total Anúncios]` nos valores e o percentual Multi-Host no centro.

| Classificação | Anúncios | Participação |
|---|---:|---:|
| Múltiplos anúncios | 32.664 | 74,10% |
| Anúncio único | 11.416 | 25,90% |
| **Total** | **44.080** | **100,00%** |

**Conclusão:** 74,10% dos anúncios pertencem a anfitriões com mais de um anúncio na coleta de São Paulo. Essa participação não corresponde ao percentual de anfitriões nem demonstra, isoladamente, que eles sejam empresas ou operadores profissionais.

### P5 — Nota média por tipo de quarto

```dax
Nota Média =
CALCULATE(
    AVERAGE(listings_clean[rating]),
    listings_clean[number_of_reviews] > 0,
    listings_clean[rating] >= 1,
    listings_clean[rating] <= 5
)
```

```dax
Anúncios Elegíveis =
CALCULATE(
    [Total Anúncios],
    listings_clean[number_of_reviews] > 0,
    listings_clean[rating] >= 1,
    listings_clean[rating] <= 5
)
```

```dax
Anúncios Excluídos =
[Total Anúncios] - [Anúncios Elegíveis]
```

Foram considerados os anúncios com pelo menos uma avaliação e nota geral entre 1 e 5, inclusive. A média atribui o mesmo peso a cada anúncio elegível, independentemente da quantidade de avaliações recebidas.

O gráfico de colunas apresenta a média por `room_type`, com escala de 0 a 5. O cartão apresenta a quantidade de anúncios excluídos do cálculo, sem excluir registros da tabela analítica.

| Tipo de acomodação | Nota média | Anúncios elegíveis (SQL) |
|---|---:|---:|
| Private room | 4,78 | 4.244 |
| Hotel room | 4,78 | 42 |
| Entire home/apt | 4,78 | 33.799 |
| Shared room | 4,72 | 185 |
| **Total elegível** | — | **38.270** |

| Indicador | Anúncios | Participação |
|---|---:|---:|
| Elegíveis | 38.270 | 86,82% |
| Excluídos | 5.810 | 13,18% |
| **Total** | **44.080** | **100,00%** |

**Conclusão:** as notas médias observadas variam entre 4,72 e 4,78. Quartos compartilhados apresentam a menor média arredondada, mas a diferença é pequena e as quantidades de anúncios elegíveis variam substancialmente entre categorias. Não foi realizado teste de significância estatística.

## Validação independente dos resultados

As consultas do arquivo [`03_business_analysis.sql`](../sql/03_business_analysis.sql) foram executadas no SQLite sobre `listings_clean`, independentemente dos cálculos DAX. A conferência compara os valores exibidos no Power BI, incluindo as dicas de ferramentas das perguntas 1 e 3, com os resultados SQL da mesma base. Os percentuais e médias foram comparados com duas casas decimais.

| Pergunta | Indicadores conferidos | SQLite | Power BI | Resultado |
|---|---|---|---|---|
| P1 | Quantidades e percentuais das quatro categorias | 38.071; 5.659; 262; 88 e respectivas participações | Mesmos valores | Coincidente |
| P2 | Composição, ordem e preços médios dos dois rankings | Morumbi: R$ 1.031,91; Cachoeirinha: R$ 239,33; demais posições conforme tabelas | Mesmos rankings e preços | Coincidente |
| P3 | Quantidades e percentuais dos dez bairros | Itaim Bibi: 4.671 (10,60%); demais posições conforme tabela | Mesmos valores | Coincidente |
| P4 | Contagens e participação por classificação | 32.664 (74,10%); 11.416 (25,90%) | Mesmos valores | Coincidente |
| P5 | Notas médias por categoria e total de excluídos | 4,78; 4,78; 4,78; 4,72; 5.810 excluídos | Mesmos valores | Coincidente |

Não foram identificadas divergências nos indicadores conferidos, considerando a precisão exibida. As contagens de apoio, como os anúncios elegíveis por tipo de quarto e o total agregado dos dez bairros, foram obtidas a partir das consultas SQL. A validação demonstra a consistência entre os dois métodos de cálculo para a coleta analisada; não demonstra a exatidão da fonte nem constitui auditoria externa.

## Limitações metodológicas

- A análise representa uma coleta pontual do Inside Airbnb; não permite inferir sazonalidade, tendências históricas ou a totalidade do mercado de hospedagem da cidade. A data efetiva da coleta é registrada em [`fontes.md`](fontes.md).

- O campo `price` representa preço anunciado, não valor efetivamente pago, receita, ocupação ou tarifa final de uma reserva. O símbolo monetário foi removido na limpeza; a interpretação em reais segue a identificação BRL observada nas informações auxiliares de cotação da fonte.
- Os 1.539 anúncios sem preço foram preservados na base, mas não participam da média de preços. O mínimo de 30 anúncios por bairro não garante 30 preços disponíveis nem representatividade estatística.
- A comparação de preços não controla composição dos tipos de acomodação, capacidade, qualidade, localização ou valores extremos.
- A classificação Multi-Host refere-se aos anúncios do mesmo anfitrião no dataset de São Paulo, não ao seu patrimônio nem à sua atividade em outras localidades.
- As notas são médias não ponderadas das avaliações gerais dos anúncios elegíveis. Os 5.810 excluídos não atendem ao conjunto de condições da análise; a contagem não deve ser interpretada automaticamente como quantidade de anúncios que nunca receberam avaliações.

## Conclusão da etapa

As cinco perguntas de negócio foram respondidas por meio de medidas DAX e visualizações no Power BI, com conferência independente em SQLite. O planejamento, os critérios de cálculo, os resultados e as limitações estão documentados para permitir a reprodução e interpretação da análise.

A próxima etapa consiste em organizar os visuais em um dashboard, aplicar filtros interativos e apresentar as principais conclusões e limitações de forma consistente.

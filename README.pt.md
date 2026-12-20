# Análise Estatística da Educação na Índia

[English](README.md) · [Português](README.pt.md)

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white) ![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat&logo=pandas&logoColor=white) ![NumPy](https://img.shields.io/badge/NumPy-013243?style=flat&logo=numpy&logoColor=white) ![Matplotlib](https://img.shields.io/badge/Matplotlib-11557C?style=flat) ![Seaborn](https://img.shields.io/badge/Seaborn-4C78A8?style=flat) ![SciPy](https://img.shields.io/badge/SciPy-0054A6?style=flat&logo=scipy&logoColor=white) ![Jupyter Notebook](https://img.shields.io/badge/Jupyter-Notebook-F37626?style=flat&logo=jupyter&logoColor=white) ![Tableau](https://img.shields.io/badge/Tableau-ready-E97627?style=flat)

**Ciência de dados educacionais · Estatística descritiva · Distribuições amostrais**

Projecto independente de portfólio, desenvolvido com assistência de IA, inspirado no Google Advanced Data Analytics. Analisa seis ficheiros históricos de dados e metadados da Índia, referentes ao ano lectivo 2015–16. A alfabetização é uma variável do Censo de 2011 segundo os metadados.

## Fase 01 — Estatística descritiva

| Indicador | Resultado |
|---|---:|
| Registos de distritos | 680 |
| Distritos com dados completos | 634 |
| Jurisdições históricas | 36 |
| Distritos excluídos da simulação | 46 |
| Média distrital de alfabetização | 73,395% |
| Mediana distrital | 73,49% |
| Desvio-padrão amostral | 10,098 pp |
| Mínimo / máximo | 37,22% / 98,76% |
| Amplitude interquartil | 14,378 pp |
| Sinalizações IQR | 3 |
| Diferença masculina–feminina média, pares distritais | 17,061 pp (n=634) |


A média é não ponderada. Três valores baixos foram sinalizados pelo método 1,5×IQR, sem exclusão automática. As diferenças entre sexos usam observações emparelhadas. Os códigos históricos permitiram juntar as 36 jurisdições, com um valor de alfabetização ausente no ficheiro secundário.

![Distribuição da alfabetização](visualizations/district_literacy.svg)
![Dispersão e valores atípicos](visualizations/literacy_boxplot.svg)
![Comparação estadual](visualizations/state_literacy.svg)
![Diferenças entre sexos](visualizations/gender_gap.svg)
![Cobertura distrital](visualizations/coverage.svg)


## Fase 02 — Distribuições amostrais

Simulações independentes com reposição a partir dos 634 distritos elegíveis, usando semente 2026 acrescida do tamanho da amostra. O erro-padrão teórico usa o desvio-padrão populacional da base empírica dividido pela raiz de n. Os percentis simulados descrevem a distribuição das médias, não constituem intervalos de confiança da alfabetização nacional actual.

| Tamanho da amostra | Repetições | Média das médias (%) | EP empírico (pp) | EP teórico (pp) |
|---:|---:|---:|---:|---:|
| 5 | 10.000 | 73,34265 | 4,53974 | 4,51261 |
| 25 | 10.000 | 73,38894 | 2,02414 | 2,01810 |
| 50 | 10.000 | 73,39199 | 1,42902 | 1,42701 |
| 100 | 10.000 | 73,41681 | 1,00348 | 1,00905 |


![Distribuições amostrais](visualizations/sampling_distributions.svg)
![Erro-padrão](visualizations/standard_error.svg)

## Entregáveis

- [Notebook 01 — Estatística descritiva](notebooks/01_descriptive_statistics.ipynb)
- [Notebook 02 — Distribuições amostrais](notebooks/02_sampling_distributions.ipynb)
- [Resumo executivo PT](reports/executive_summary.pt.md) · [Resumo executivo EN](reports/executive_summary.en.md)
- [Resultados e hashes](results/summary.json) · [Resumo estadual](results/state_summary.csv) · [Simulações](results/sampling_summary.csv)
- [Exportação para Tableau](tableau/README.md)
- [Pipeline Python](src/analysis.py) · [Testes](tests/test_analysis.py)

## Reprodução

Coloca os seis ficheiros autorizados na pasta `data/`, conforme [instruções](data/README.md).
```bash
pip install -r requirements.txt
python src/analysis.py --data data --out .
python -m unittest discover -s tests -v
```

Para o notebook: `pip install jupyter`. Os outputs foram capturados mediante execução sequencial em Python, sem kernel Jupyter.

## Limitações

Dados históricos, não indicadores oficiais actuais. Registos incompletos podem introduzir enviesamento. A amostragem representa apenas os 634 distritos elegíveis. A média distrital não ponderada não é uma estimativa da taxa nacional por pessoa. Não calculámos indicadores per capita por inconsistências nas unidades de população; inventários de escolas primárias e secundárias podem sobrepor-se e não foram somados. Sem limites geográficos, não produzimos mapa. Os dados Tableau estão preparados, mas a visualização não foi publicada.

Fonte: [Education in India (Kaggle)](https://www.kaggle.com/datasets/rajanand/education-in-india) e metadados associados. Os dados brutos não foram redistribuídos, pois não foram confirmados os termos de redistribuição.

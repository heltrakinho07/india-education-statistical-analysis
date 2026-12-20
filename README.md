# India Education Statistical Analysis

[English](README.md) · [Português](README.pt.md)

![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white) ![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat&logo=pandas&logoColor=white) ![NumPy](https://img.shields.io/badge/NumPy-013243?style=flat&logo=numpy&logoColor=white) ![Matplotlib](https://img.shields.io/badge/Matplotlib-11557C?style=flat) ![Seaborn](https://img.shields.io/badge/Seaborn-4C78A8?style=flat) ![SciPy](https://img.shields.io/badge/SciPy-0054A6?style=flat&logo=scipy&logoColor=white) ![Jupyter Notebook](https://img.shields.io/badge/Jupyter-Notebook-F37626?style=flat&logo=jupyter&logoColor=white) ![Tableau](https://img.shields.io/badge/Tableau-ready-E97627?style=flat)

**Education data science · Descriptive statistics · Sampling distributions**

An independent AI-assisted portfolio application inspired by Google Advanced Data Analytics. It uses six historical India education data and metadata files (school year 2015–16), including district, elementary and secondary tables, and reconstructs the seven-field course subset. The source metadata identifies literacy as a Census 2011 field.

## Phase 01 — Descriptive statistics

| Measure | Result |
|---|---:|
| District rows | 680 |
| Complete-case frame | 634 |
| Historical jurisdictions | 36 |
| Missing core districts | 46 |
| Mean district literacy | 73.395% |
| Median district literacy | 73.49% |
| Sample standard deviation | 10.098 pp |
| Minimum / maximum | 37.22% / 98.76% |
| IQR | 14.378 pp |
| IQR flags | 3 |
| Mean paired district male–female literacy gap | 17.061 pp (n=634) |


The district mean is unweighted. Three low values are flagged by the 1.5×IQR rule; flags are not automatically deleted. Gender gaps use paired observations. State indicators are matched by historical state code; all 36 join successfully, with one missing secondary-file literacy value.

![District literacy distribution](visualizations/district_literacy.svg)
![Literacy spread](visualizations/literacy_boxplot.svg)
![State literacy comparison](visualizations/state_literacy.svg)
![Reported gender gaps](visualizations/gender_gap.svg)
![District coverage](visualizations/coverage.svg)


## Phase 02 — Sampling distributions

Repeated independent draws with replacement from the complete-case district frame, with base seed 2026 plus sample size. The analytical SE uses the empirical frame population SD divided by √n. Simulated percentiles characterize the sample-mean distribution, not a confidence interval for present-day national literacy.

| Sample size | Repetitions | Mean of means (%) | Empirical SE (pp) | Theoretical SE (pp) |
|---:|---:|---:|---:|---:|
| 5 | 10,000 | 73.34265 | 4.53974 | 4.51261 |
| 25 | 10,000 | 73.38894 | 2.02414 | 2.01810 |
| 50 | 10,000 | 73.39199 | 1.42902 | 1.42701 |
| 100 | 10,000 | 73.41681 | 1.00348 | 1.00905 |


![Sampling distributions](visualizations/sampling_distributions.svg)
![Standard error](visualizations/standard_error.svg)

## Deliverables

- [01 — Descriptive statistics notebook](notebooks/01_descriptive_statistics.ipynb)
- [02 — Sampling notebook](notebooks/02_sampling_distributions.ipynb)
- [English executive summary](reports/executive_summary.en.md) · [Portuguese executive summary](reports/executive_summary.pt.md)
- [Results and input hashes](results/summary.json) · [State summary](results/state_summary.csv) · [Sampling summary](results/sampling_summary.csv)
- [Tableau-ready aggregate](tableau/README.md)
- [Python pipeline](src/analysis.py) · [Unit tests](tests/test_analysis.py)

## Reproduce

Download authorized copies of the six files described in [data instructions](data/README.md).
```bash
pip install -r requirements.txt
python src/analysis.py --data data --out .
python -m unittest discover -s tests -v
```

Optional notebook environment: `pip install jupyter`. The notebook contains actual recorded sequential Python cell outputs; it was not executed by a Jupyter kernel in the original environment.

## Scope and limitations

This is a historical educational dataset, not current official statistics. Missing districts may introduce selection bias. Sample draws reflect the 634 eligible districts only, not all residents or schools. Literacy is district-level and unweighted; no national population estimate is claimed. Population units are inconsistent in source files and were not used for per-capita rates. School inventories from elementary and secondary files can overlap and are not added. No geographic boundaries were provided; no map is claimed. Tableau export is ready, but the workbook is not published.

Source: [Education in India (Kaggle)](https://www.kaggle.com/datasets/rajanand/education-in-india) and accompanying metadata. Raw datasets are not redistributed because redistribution terms have not been verified. All published analytical outputs derive from the supplied files.

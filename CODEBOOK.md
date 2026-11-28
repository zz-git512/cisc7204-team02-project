# Codebook — CISC7204 Class E Team 02

Companion to `cisc7204-Class_E-Team_02-Analysis.ipynb`. Defines every variable, the sample-flow stages, cleaning rules, methods and figure inventory.

## 1. Source data

`movies.csv` — Kaggle *Movie Industry* dataset (Daniel Grijalva), downloaded 6 November 2026.
Source: https://www.kaggle.com/datasets/danielgrijalvas/movies
SHA-256: `addcc5390a8ebca83ff24f8b8de9341ca21ed8572931fd0a055b7c212d21e142`
7,668 rows, 15 columns, release years 1980–2020.
A second public dataset is documented as a reference source in the proposal: *The Movies Dataset* (45K films), https://www.kaggle.com/datasets/rounakbanik/the-movies-dataset .

## 2. Variables used in the analysis

| Variable | Type | Definition | Source column / construction |
|---|---|---|---|
| `gross` | numeric | Worldwide gross box-office revenue, nominal US dollars | `gross` |
| `log_gross` | numeric | log10(gross); outcome variable, reduces right-skew | `np.log10(gross)` |
| `runtime` | numeric | Film length in minutes | `runtime` |
| `runtime_bin` | ordered factor | Four groups: `≤90`, `90-120`, `120-150`, `>150`; upper boundary included | `pd.cut(runtime, [0,90,120,150,inf], right=True)` |
| `genre` | string | Raw genre field from the source | `genre` |
| `primary_genre` | nominal factor | Primary genre; one of eight categories with ≥50 films: Action, Adventure, Animation, Biography, Comedy, Crime, Drama, Horror | `genre.astype(str)` then filter `value_counts() ≥ 50` |
| `budget` | numeric | Production budget, nominal US dollars | `budget` |
| `log_budget` | numeric | log10(budget); covariate, positive values only | `np.log10(budget)` where `budget > 0` |
| `year` | integer | Release year; used only as a sensitivity control | `year` |

Unused source columns (director, actors, rating, votes, etc.) are retained in `movies.csv` but not entered into the models.

## 3. Sample-flow stages

| Stage | n | % of raw | Rule |
|---|---|---|---|
| Raw | 7,668 | 100.0% | All records in `movies.csv` |
| Basic cleaning | 7,478 | 97.5% | Drop missing runtime / genre / gross; drop non-positive runtime or gross |
| Genre-qualified analysis | 7,369 | 96.1% | Keep the eight primary genres with ≥50 films; 300-minute cap removed (2 longer films retained) |
| Positive-budget regression | 5,352 | 69.8% | Keep `budget > 0` records for the OLS model |

Every model reports its own n; counts are not interchangeable across stages.

## 4. Cleaning rules and decisions

1. Numeric coercion on `runtime`, `gross`, `budget` (`pd.to_numeric(errors="coerce")`).
2. Drop rows with null runtime, genre or gross; drop rows with runtime ≤ 0 or gross ≤ 0.
3. Define four runtime bins with the upper boundary included in the lower bin.
4. Take `primary_genre` directly from the single source `genre` column (the source lists one primary genre per film).
5. Restrict to genres with at least 50 films → eight categories.
6. Do **not** impose a 300-minute upper cap; two films above 300 minutes remain in the analysis.
7. No imputation for empty runtime×genre cells; lines on the interaction plot stop where data are absent.
8. Assertions: no nulls in key analytical fields; analysis retention > 80%.

## 5. Methods

- **Descriptive:** `groupby` means and standard deviations of `log_gross` by runtime bin and by genre; `crosstab` of runtime × genre counts.
- **Group differences:** two one-way ANOVAs (Type II) on `log_gross` for runtime and genre, with η² effect sizes; Tukey HSD post-hoc for runtime.
- **Interaction:** nested F-test comparing additive vs full-interaction OLS models (`compare_f_test`); reported as exploratory because two cells are empty (19 rather than 21 estimable directions).
- **Adjusted model:** OLS `log_gross ~ C(runtime_bin) + C(primary_genre) + log_budget` with HC3 heteroskedasticity-robust standard errors; n = 5,352, in-sample R² = 0.452.
- **Diagnostics:** Breusch–Pagan test for heteroskedasticity (p ≈ 1e-60), Jarque–Bera for residual normality (p ≈ 0), residuals-vs-fitted and normal Q–Q plots, and a year-controlled sensitivity model (R² = 0.469).
- All inference is associational; no causal claim is made.

## 6. Figure inventory (in `analysis_outputs/`)

| Figure | File | Content |
|---|---|---|
| Figure 1 | `runtime_means.png` | Mean log10(gross) by runtime bin; bars from zero, n labelled; n = 7,369 |
| Figure 2 | `cell_counts.png` | Heatmap of runtime × genre sample counts; zero = no observed films |
| Figure 3 | `interaction.png` | Descriptive mean lines by genre; lines stop at empty cells |
| Figure 4 | `regression_diagnostics.png` | Residuals vs fitted and normal Q–Q for the budget regression |

Each figure's five visual-design answers (01–05) are written in markdown cells in the Notebook.

## 7. Exported evidence tables (in `analysis_outputs/`)

- `sample_flow.csv` — the four-stage sample flow.
- `runtime_description.csv`, `genre_description.csv` — group counts, means, standard deviations.
- `runtime_genre_counts.csv` — runtime × genre crosstab.
- `regression_HC3.csv` — coefficients, HC3 standard errors, p-values, 95% confidence intervals.
- `summary.json` — all headline statistics (F, p, η², R², coefficients, checksums).

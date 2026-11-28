# CISC7204 Class E Team 02 — Final Project Archive

**Project:** Analyzing the Impact of Movie Runtime and Genre on Worldwide Box Office Revenue (1980–2020)

**Team:** Class E — Team 02, University of Macau, CISC7204 Data Science and Data Visualization (2026/2027 Semester 1)

**Members:** ZHOU JIN (MC655525), Yifan Zhang (MC653871), LIU ZHIYI (MC653901), Haoyu Wang (MC654262), LI XINHANG (MC653425), Laizinai Abulikemu (MC654214)

---

## 1. What is in this submission

This archive is the complete, reproducible package for our data-science project. It contains:

| Item | File / folder | Description |
|---|---|---|
| README | `README.md` | This file — contents, installation guide, test-run instructions |
| Data set | `movies.csv` | Full raw data set (7,668 rows × 15 columns, release years 1980–2020), from Kaggle *Movie Industry* |
| Data set note | `SOURCE_AND_REPRODUCTION.txt` | Source URL, download date, SHA-256 checksum, reproduction steps |
| Jupyter Notebook | `cisc7204-Class_E-Team_02-Analysis.ipynb` | Full analysis with executed outputs; includes markdown cells answering the five visual-design questions for every figure |
| Codebook | `CODEBOOK.md` | Variable definitions, sample-flow stages, cleaning rules, methods, figure inventory |
| Script | `analysis.py` | Command-line version of the notebook; regenerates every table and figure |
| Requirements | `requirements.txt` | Pinned Python package versions |
| Visualisations | `analysis_outputs/*.png` | Four high-resolution figures (180 dpi) used in the report and slides |
| Evidence tables | `analysis_outputs/*.csv`, `summary.json` | Exported sample flow, group descriptions, regression coefficients and all headline statistics |
The Notebook's markdown cells answer, for each visual, the five required questions (01–05) on effective visual design (Cairo).

---

## 2. Installation guide (test-run your work)

The analysis was executed with Python 3.13. Any Python 3.10+ should work.

1. **Unzip** this archive into an empty folder, e.g.
   ```
   unzip cisc7204-Class_E-Team_02-FinalProjectArchive.zip -d project
   cd project
   ```
   (On Windows, right-click → Extract All.)

2. **Create and activate a virtual environment** (recommended):
   ```
   python -m venv .venv
   source .venv/bin/activate          # macOS / Linux
   .venv\Scripts\activate             # Windows
   ```

3. **Install the pinned dependencies**:
   ```
   pip install -r requirements.txt
   ```
   This installs numpy 2.3.5, pandas 2.2.3, matplotlib 3.10.8, seaborn 0.13.2, scipy 1.17.0, statsmodels 0.15.0, patsy 1.0.3, plus jupyter and ipykernel.

4. **Verify the data file**: `movies.csv` must be in the working directory. If it is missing, `analysis.py` downloads it automatically from the Kaggle endpoint in `SOURCE_AND_REPRODUCTION.txt`. The file's SHA-256 must be:
   ```
   addcc5390a8ebca83ff24f8b8de9341ca21ed8572931fd0a055b7c212d21e142
   ```

---

## 3. Test-run instructions

**Option A — run the script (fastest):**
```
python analysis.py
```
Expected console output:
- Source rows: 7668, Columns: 15, Years: 1980 to 2020
- SHA-256 matching the value above
- Sample flow: 7,668 → 7,478 → 7,369 → 5,352 (97.5% / 96.1% / 69.8% of raw)
- Eight genres; 2 films over 300 minutes retained

The script rewrites all files in `analysis_outputs/`.

**Option B — run the notebook:**
```
jupyter notebook cisc7204-Class_E-Team_02-Analysis.ipynb
```
Then **Kernel → Restart & Run All**. Every code cell executes top to bottom without manual edits; figures and tables regenerate, and the markdown cells contain the written answers to visual-design questions 01–05.

**Verification checklist:**
- No nulls in runtime bin, primary genre or log gross (asserted in the script)
- Analysis retention above 80% (asserted)
- Every number quoted in the PDF report appears in `analysis_outputs/summary.json`
- Figures use a zero baseline for bars, colour-blind-safe palettes, and labels with n

---

## 4. Reproducibility and data safety

- No AI-generated data; all numbers come from the executed notebook on the real Kaggle dataset.
- Raw data is never overwritten; exclusions are logged and reported in the sample-flow table.
- The 300-minute upper cap of an earlier draft was removed; two longer films are retained, and every model reports its own n.
- Budget is missing for 30.2% of films, so the regression uses 69.8% of the raw sample; this coverage is disclosed and no causal claim is made.

**GitHub repository (deliverable 7):** upload this same folder to a **public** GitHub repository and paste its URL here before submission, e.g. `https://github.com/<your-account>/cisc7204-team02-project`. The repository must contain all components of this archive (README, data, notebook, codebook, figures, script). See the submission instructions accompanying this archive for the exact URL field.

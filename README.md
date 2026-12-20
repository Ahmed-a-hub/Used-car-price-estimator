# Used Car Price Intelligence & Market Analytics System

An AI-driven platform for multi-source used-car price estimation, historical price
trend analysis, vehicle depreciation prediction and used-car market demand
forecasting. It uses ads from Pakistan (Motors.pk) and, as a second market, the
United Arab Emirates (CarSwitch). `docs/data_sources.md` explains why we chose them.

This is a university Data Science semester project. **Deliverable 1** covers data
collection, data cleaning and exploratory data analysis (EDA). No models are
trained yet.

## Team and roles

| Member | Role |
|---|---|
| M. Ahmed Nadeem | Team lead & data engineer: GitHub repository, Motors.pk scraper, merging sources. Later: Python backend (FastAPI) and deployment |
| M. Nouman Altaf | Data cleaning lead: CarSwitch scraper, cleaning notebook, clean dataset. Later: feature selection, model training and tuning |
| Rana Abdullah | EDA & documentation lead: EDA notebook, charts, data dictionary, reports. Later: React frontend and charts |

## Status of the data

**The dataset does not have 2,500 records yet.** The exact counts are in
`dataset/processed/cleaning_log.csv`. All rows are real ads. Large Pakistani sites forbid
scraping and CarSwitch stopped answering our scraper, so we need written permission or
another source. Details are in `docs/data_sources.md`.

## Sources

| Source | Country |
|---|---|
| [Motors.pk](https://www.motors.pk) | Pakistan |
| [CarSwitch](https://carswitch.com) | United Arab Emirates |

Exchange rate: [Rates By Exchange Rate API](https://www.exchangerate-api.com).

## How to run

You need Python 3.11 or newer. Run these commands in the project folder (Windows):

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

To repeat the analysis with the data in this project:

1. `python src/scraping/merge_sources.py`
2. Open `notebooks/cleaning_used_cars.ipynb` and run all cells.
3. Open `notebooks/eda_used_cars.ipynb` and run all cells.
4. `python src/reports/build_report.py` creates the Word document.

To collect new ads (first read `docs/data_sources.md`):

1. `python src/scraping/robots_check.py`
2. `python src/scraping/motorspk_scraper.py --resume`

`--limit 20` opens only 20 ads, for a test. `--resume` keeps the ads that are already saved.
Do not run `carswitch_scraper.py` again without permission from CarSwitch.

## Folders

| Folder | What is inside |
|---|---|
| `src/scraping/` | robots.txt check, the two scrapers and the merge script |
| `src/reports/` | Script that creates the Word document |
| `dataset/raw/` | Ads exactly as collected, and the log of every request |
| `dataset/processed/` | Clean dataset and the log of cleaning steps |
| `notebooks/` | Cleaning and EDA notebooks |
| `docs/` | Report, sources, data dictionary, viva notes and chart images |

## Deliverable 2: model training and tuning

The notebook `notebooks/model_training_tuning.ipynb` compares five models (Dummy, Ridge, KNN, Random Forest,
XGBoost), tunes them and tests the best one once. **Best model: tuned Ridge**, test MAE about 10.1 lakh PKR,
R² 0.78, median error 26% (58 test cars). Details and limitations are in the notebook and in
`docs/Used_Car_Price_Intelligence_Deliverable2.docx`.

**Run the notebook:** activate `.venv`, run `pip install -r requirements.txt`, open the notebook and choose
"Restart & Run All". It takes about 2 minutes, mostly for tuning.

| Where | What |
|---|---|
| `models/final_price_model.joblib` | Saved final pipeline (preparation + model) |
| `models/model_metadata.json` | Features, best settings, scores, training ranges and ads per make/model |
| `results/` | Preprocessing comparison, results before and after tuning, comparison table, test results |
| `docs/figures/d2/` | Charts for the report |
| `src/modeling/predict.py` | Predicts the price of one car |
| `src/reports/build_report_d2.py` | Creates the Deliverable 2 Word document |

**Predict one car:**

```
python src/modeling/predict.py --make Toyota --model Corolla --year 2015 --mileage 90000
```

Optional: `--country`, `--city`, `--color`, `--fuel-type`, `--transmission`, `--engine-cc`. The script prints a
warning when the prediction should not be trusted (rare model, year or mileage outside the training data, UAE car).

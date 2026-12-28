# Used Car Price Intelligence & Market Analytics System

A web application that estimates the asking price of a used car in Pakistan or the UAE, shows how its value may fall
over 5 years, and explains the used-car market with charts. It learned from real online ads that we collected
ourselves, and it warns the user when an estimate should not be trusted.

University semester project for **CS4135 Data Science Technologies**.

## Public link

- **Application:** https://used-car-price-pk.onrender.com
- **API health check:** https://used-car-price-pk-api.onrender.com/api/health

The free server sleeps when nobody uses it. The first request can take up to about a minute.

## Team and roles

| Member | Role | Deliverable 3 responsibility |
|---|---|---|
| M. Ahmed Nadeem (F2024065350) | Team lead & backend engineer | FastAPI backend, model loading, deployment on Render, README |
| M. Nouman Altaf (F2024065322) | ML integration lead | Prediction logic, input validation, confidence warnings, insights data, API tests |
| Rana Abdullah (F2024065244) | Frontend & documentation lead | React frontend, charts, About page, final report, presentation slides |

## Results in short

| | |
|---|---|
| Data | 288 clean ads: 239 from [Motors.pk](https://www.motors.pk) (Pakistan), 49 from [CarSwitch](https://carswitch.com) (UAE) |
| Best model | Tuned Ridge Regression, chosen from four models |
| Test result | Average error (MAE) 10.1 lakh PKR, R² 0.78, median error 26% (58 test cars) |

**The course asks for 2,500 records and we have 288.** Large Pakistani sites forbid scraping and CarSwitch stopped
answering our scraper. No data was invented. See `docs/data_sources.md`.

## Screenshots

| Page | Image |
|---|---|
| Home | [home.png](docs/figures/d3/home.png) |
| Price Estimator | [estimator.png](docs/figures/d3/estimator.png) |
| Invalid input | [invalid_input.png](docs/figures/d3/invalid_input.png) |
| Depreciation | [depreciation.png](docs/figures/d3/depreciation.png) |
| Market Insights | [insights.png](docs/figures/d3/insights.png) |
| About | [about.png](docs/figures/d3/about.png) |

## Run the application on your computer

You need Python 3.14 and Node.js 20 or newer. The commands are for Windows and start in the project folder.

**1. Backend** (first terminal):

```
python -m venv .venv
.venv\Scripts\activate
pip install -r backend/requirements.txt
cd backend
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs to try the API.

**2. Frontend** (second terminal):

```
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

| Setting | Where | Meaning |
|---|---|---|
| `VITE_API_URL` | frontend, see `frontend/.env.example` | Address of the backend. Default: `http://127.0.0.1:8000` |
| `ALLOWED_ORIGINS` | backend | Public frontend address that may call the API. Localhost always works |

## Run the tests

```
cd backend
python -m pytest
```

## API

| Endpoint | What it does |
|---|---|
| `GET /api/health` | Shows that the server is running |
| `GET /api/options` | Dropdown values and number limits |
| `POST /api/predict` | Estimated price, price range, confidence level and warnings |
| `POST /api/depreciation` | Estimated value now and after 1 to 5 years |
| `GET /api/insights` | Numbers for the charts |

Wrong or missing input returns HTTP 422 with one short message for each wrong field.

## Deployment

`render.yaml` creates both services on [Render](https://render.com): sign in with GitHub, choose **New > Blueprint** and
select this repository. If Render gives a service a different address, change the two URLs in `render.yaml` and push.

## Folders

| Folder | What is inside |
|---|---|
| `backend/app/` | `main.py` (routes), `schemas.py` (input checks), `model_service.py` (model, warnings), `insights.py` (chart data) |
| `backend/scripts/` | `build_insights.py` creates `backend/data/insights.json` from the clean dataset |
| `backend/tests/` | API tests |
| `frontend/src/` | React app: `pages/`, `components/` and `api.js` (calls to the backend) |
| `models/` | Saved model and its metadata |
| `results/` | Model comparison, tuning and test results |
| `notebooks/` | Cleaning, EDA and model training |
| `dataset/` | `raw/` ads as collected, `processed/` clean dataset and cleaning log |
| `src/scraping/` | robots.txt check, scrapers and merge script |
| `src/modeling/` | `predict.py`: predict one car in the terminal |
| `src/reports/` | Scripts that create the Word reports and the slides |
| `docs/` | Reports, slides, demo script, viva notes, data dictionary and charts |

## Repeat the earlier deliverables

First run `pip install -r requirements.txt` in the activated `.venv`.

**Data and EDA (Deliverable 1):**

1. `python src/scraping/merge_sources.py`
2. Run all cells of `notebooks/cleaning_used_cars.ipynb`, then `notebooks/eda_used_cars.ipynb`.

To collect new ads, first read `docs/data_sources.md`, then run `python src/scraping/robots_check.py` and
`python src/scraping/motorspk_scraper.py --resume` (`--limit 20` opens only 20 ads, for a test).
Do not run `carswitch_scraper.py` again without permission from CarSwitch.

**Model training (Deliverable 2):** run all cells of `notebooks/model_training_tuning.ipynb` (about 2 minutes).
Predict one car in the terminal:

```
python src/modeling/predict.py --make Toyota --model Corolla --year 2015 --mileage 90000
```

**Documents:** `python src/reports/build_final_report.py` and `python src/reports/build_slides.py` (needs `python-pptx`).

Exchange rate: [Rates By Exchange Rate API](https://www.exchangerate-api.com).

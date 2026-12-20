"""Creates the Word document for Deliverable 2 (model training and tuning).

The numbers come from results/ and models/model_metadata.json, so after running the notebook
again you only need to run this script.

Run:  python src/reports/build_report_d2.py
"""

import json
import re
from datetime import date
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[2]
FIGURES = ROOT / "docs/figures/d2"
RESULTS = ROOT / "results"
REPO = "https://github.com/Ahmed-a-hub/Used-car-price-estimator"
LAKH = 100_000

data = pd.read_csv(ROOT / "dataset/processed/used_cars_clean.csv")
meta = json.loads((ROOT / "models/model_metadata.json").read_text())
prep = pd.read_csv(RESULTS / "preprocessing_comparison.csv")
before = pd.read_csv(RESULTS / "results_before_tuning.csv")
after = pd.read_csv(RESULTS / "results_after_tuning.csv")
compare = pd.read_csv(RESULTS / "tuning_comparison_before_after.csv")
test = pd.read_csv(RESULTS / "final_test_results.csv").iloc[0]

doc = Document()


# --- Small helpers (same style as the Deliverable 1 report) -------------------
def shade(cell, color):
    element = OxmlElement("w:shd")
    for name, value in (("val", "clear"), ("color", "auto"), ("fill", color)):
        element.set(qn(f"w:{name}"), value)
    cell._tc.get_or_add_tcPr().append(element)


def paragraph(text, style=None):
    """Add a paragraph. Text between ** ** becomes bold."""
    p = doc.add_paragraph(style=style)
    for i, part in enumerate(re.split(r"\*\*", text)):
        p.add_run(part).bold = i % 2 == 1
    return p


def bullets(lines):
    for line in lines:
        paragraph(line, "List Bullet")


def table(headers, rows, widths):
    """Add a table. widths are in cm and should add up to about 16.5."""
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.autofit = False
    for cell, text in zip(t.rows[0].cells, headers):
        cell.text = ""
        run = cell.paragraphs[0].add_run(text)
        run.bold = True
        run.font.color.rgb = RGBColor(255, 255, 255)
        shade(cell, "000000")
    repeat = OxmlElement("w:tblHeader")
    repeat.set(qn("w:val"), "true")
    t.rows[0]._tr.get_or_add_trPr().append(repeat)
    for row in rows:
        new_row = t.add_row()
        new_row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for cell, value in zip(new_row.cells, row):
            cell.text = str(value)
    for row in t.rows:
        for cell, width in zip(row.cells, widths):
            cell.width = Cm(width)
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(2)
                for run in p.runs:
                    run.font.size = Pt(9.5)
    doc.add_paragraph()


figure_number = 0


def figure(name, caption, width=16):
    global figure_number
    figure_number += 1
    doc.add_picture(str(FIGURES / f"{name}.png"), width=Cm(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[-1].paragraph_format.keep_with_next = True
    p = doc.add_paragraph(f"Figure {figure_number}: {caption}", style="Caption")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER


def lakh(value):
    return f"{value / LAKH:.2f}"


def mean_std(row, metric, scale=LAKH, unit=""):
    return f"{row[f'{metric}_mean'] / scale:.2f} ± {row[f'{metric}_std'] / scale:.2f}{unit}"


# --- Page and text style -------------------------------------------------------
section = doc.sections[0]
section.page_width, section.page_height = Cm(21), Cm(29.7)
section.left_margin = section.right_margin = Cm(2.2)
section.top_margin = section.bottom_margin = Cm(2.2)
default_fonts = doc.styles.element.find(".//" + qn("w:docDefaults")).find(".//" + qn("w:rFonts"))
default_fonts.attrib.clear()
for name in ("ascii", "hAnsi", "cs"):
    default_fonts.set(qn(f"w:{name}"), "Calibri")
doc.styles["Normal"].font.name = "Calibri"
doc.styles["Normal"].font.size = Pt(11)
doc.styles["Normal"].paragraph_format.space_after = Pt(6)
for level, size in ((1, 16), (2, 13)):
    style = doc.styles[f"Heading {level}"]
    style.font.size = Pt(size)
    # The template's blue is a theme colour, and Word prefers it over our black, so remove it first.
    # It is stored twice: in the heading style and in its linked "Heading Char" style.
    linked = next(x for x in doc.styles if x.name == f"Heading {level} Char")
    for heading_style in (style, linked):
        for color in heading_style.element.rPr.findall(qn("w:color")):
            heading_style.element.rPr.remove(color)
        heading_style.font.color.rgb = RGBColor(0, 0, 0)
doc.styles["Caption"].font.color.rgb = RGBColor(0x55, 0x55, 0x55)
doc.styles["Caption"].font.size = Pt(9.5)

footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = footer.add_run()
for kind, text in (("begin", None), (None, "PAGE"), ("end", None)):
    element = OxmlElement("w:fldChar" if kind else "w:instrText")
    if kind:
        element.set(qn("w:fldCharType"), kind)
    else:
        element.text = text
    run._r.append(element)

# --- 1. Cover page -------------------------------------------------------------
for _ in range(5):
    doc.add_paragraph()
for text, size, bold in (
    ("Used Car Price Intelligence & Market Analytics System", 26, True),
    ("Multi-source used-car price estimation, depreciation and market analysis", 14, False),
    ("", 12, False),
    ("CS4135 Data Science Technologies", 14, True),
    ("Deliverable 2: Model Training and Tuning", 14, False),
    ("", 12, False),
    ("Group members", 12, True),
    ("M. Ahmed Nadeem (F2024065350)", 12, False),
    ("M. Nouman Altaf (F2024065322)", 12, False),
    ("Rana Abdullah (F2024065244)", 12, False),
    ("", 12, False),
    (REPO, 11, False),
    (f"{date.today():%d %B %Y}", 11, False),
):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(size)
    if size == 26:
        r.font.color.rgb = RGBColor(0, 0, 0)
doc.add_page_break()

# --- 2. Members ----------------------------------------------------------------
doc.add_heading("1. Group Members and Roles", 1)
table(["Member", "Role", "Deliverable 2 responsibility"], [
    ["M. Ahmed Nadeem (F2024065350)", "Team lead & data engineer",
     "Repository, data loading and train/test split, saving the final model, prediction script"],
    ["M. Nouman Altaf (F2024065322)", "Machine learning lead",
     "Feature selection, model training, hyperparameter tuning, model comparison"],
    ["Rana Abdullah (F2024065244)", "Evaluation & documentation lead",
     "Metrics, error analysis, limitations, charts, Deliverable 2 report"],
], [3.8, 4.2, 8.5])

# --- 3. Dataset recap ------------------------------------------------------------
doc.add_heading("2. Recap of the Dataset", 1)
counts = data["country"].value_counts()
paragraph(f"We use only the clean dataset from Deliverable 1: **{len(data)} real used-car ads** with {data.shape[1]} "
          "columns, collected from two websites whose terms allow it. UAE prices were converted to rupees at one fixed "
          "rate. No data was invented. The course asks for 2,500 records; we do not have that many yet (see the "
          "Deliverable 1 report), so all results below come from a small dataset and have wide uncertainty.")
table(["Source", "Country", "Clean ads"], [
    ["Motors.pk", "Pakistan", counts.get("Pakistan", 0)],
    ["CarSwitch", "United Arab Emirates", counts.get("UAE", 0)],
    ["Total", "", len(data)],
], [5, 6, 4])

# --- 4. Problem framing ----------------------------------------------------------
doc.add_heading("3. Problem Framing", 1)
paragraph("This is a **regression** problem: the model predicts a number, the asking price of a used car in rupees "
          "(**price_pkr**), from the car's details such as make, model, age and mileage.")
paragraph("Prices are **right-skewed**: most cars are cheap and a few are very expensive (skew 3.2). We train the "
          "models on **log(price)**, which is almost symmetric (skew −0.1). Then a 10% mistake counts the same for a "
          "cheap and an expensive car, and the few expensive cars do not control the model. "
          "TransformedTargetRegressor turns the predictions back into rupees, so all reported errors are in PKR.")
figure("01_price_distribution", "Price is right-skewed; log(price) is close to a bell curve.")

# --- 5. Leakage --------------------------------------------------------------------
doc.add_heading("4. Preventing Data Leakage", 1)
paragraph("Data leakage means an input gives away the answer, so the model looks good in testing but fails on new "
          "cars. We removed these columns before training:")
table(["Column", "Why we drop it"], [
    ["price_lakh", "Leakage: price_pkr / 100,000"],
    ["price_local", "Leakage: the same price in AED or PKR"],
    ["currency", "Comes with price_local, and is always the same as country"],
    ["ad_id", "ID number, says nothing about the car"],
    ["source", "Always the same as country"],
    ["year", "Same information as car_age"],
    ["mileage_is_estimate", "About how the website wrote mileage, almost the same as country"],
    ["ad_date, ad_month", "Empty for all 239 Pakistani ads (83%)"],
    ["version, body_type", "\"Unknown\" for 83% of cars (removed during feature selection)"],
], [4.5, 12])
bullets([
    "The train/test split happens **before** any fitting.",
    "Imputing, scaling and one-hot encoding are **inside one scikit-learn Pipeline**, so in cross-validation they "
    "learn only from the training folds.",
    "The test set was used **once**, at the very end.",
    "random_state = 42 everywhere, so the results can be repeated.",
])

# --- 6. Split ------------------------------------------------------------------------
doc.add_heading("5. Train/Test Split and Cross-Validation", 1)
paragraph(f"**Random 80/20 split, stratified by country** ({meta['train_rows']} training cars, {meta['test_rows']} test "
          "cars), and **5-fold KFold** cross-validation (shuffled) on the training set.")
paragraph("**Why not a time-based split?** The course asks to train on the past and test on the future when data is "
          "time-ordered. Ours is not: 239 of the 288 ads (all of Motors.pk) have no ad date, so they cannot be sorted "
          "by time. Stratifying by country keeps the share of UAE cars equal in both parts.")

# --- 7. Features ---------------------------------------------------------------------
doc.add_heading("6. Feature Selection and Extraction", 1)
doc.add_heading("New features (extraction)", 2)
bullets([
    "**mileage_per_year** = mileage_km / max(car_age, 1): how hard the car was used. It uses only the car's own row, "
    "so it cannot leak.",
    "**Rare categories:** makes, models, cities and colours with too few training ads are grouped into one "
    "\"infrequent\" group by the one-hot encoder (inside the pipeline). The limit was tuned in section 11; all models "
    "chose 1 or 2.",
    "**version** was dropped: it is \"Unknown\" for 83% of cars and almost unique for the rest.",
])
doc.add_heading("Selection methods (training data only)", 2)
bullets([
    "**Spearman correlation** of each number column with log(price): car_age −0.71, engine_cc +0.33, "
    "mileage_per_year +0.30, mileage_km −0.20.",
    "**Mutual information:** how much a feature tells us about price; works for text columns too.",
    "**Random Forest importance:** how much a quick forest relies on each feature.",
])
figure("03_feature_scores", "Mutual information and Random Forest importance on the training set.")
paragraph(f"**Final features ({len(meta['features'])}):** " + ", ".join(meta["features"]) + ". Age, make and model "
          "matter most. Country is kept because the two markets price the same car differently.")

# --- 8. Preprocessing decision -----------------------------------------------------------
doc.add_heading("7. Preprocessing Decision", 1)
paragraph("We compared two approaches for two decisions with 5-fold CV on the training set, using Ridge and KNN:")
table(["Decision", "Option", "Model", "MAE (lakh)", "R²"],
      [[r["Decision"], r["Option"], r["Model"], mean_std(r, "MAE"), f"{r['R2_mean']:.3f}"] for _, r in prep.iterrows()],
      [3, 4.5, 2, 4.5, 2.5])
figure("04_preprocessing_comparison", "Cross-validated MAE for each preprocessing option (lower is better).")
bullets([
    "**Imputation: KNNImputer wins by a small margin.** It fills a missing engine size from the 5 most similar cars "
    "that have one, which is a better guess than one median for all cars.",
    "**Scaling: StandardScaler wins.** Without scaling, KNN gets much worse (MAE 18.3 instead of 15.5 lakh) because "
    "mileage, with values up to 500,000, decides which cars are \"neighbours\". Ridge was a little better without "
    "scaling, but the KNN loss is much larger. Tree models are not affected by scaling.",
])

# --- 9. Models ------------------------------------------------------------------------------
doc.add_heading("8. Models Used", 1)
bullets([
    "**Dummy (mean):** always predicts the average training price. A reference: real models must beat it.",
    "**Ridge Regression:** price = sum of (weight × feature), with a penalty that keeps the weights small.",
    "**KNN Regressor:** averages the prices of the K most similar cars in the training set.",
    "**Random Forest:** many decision trees, each on a random sample of cars and features; their answers are averaged.",
    "**XGBoost:** trees built one after another; each new tree corrects the mistakes of the trees before it.",
])

# --- 10. Metrics ------------------------------------------------------------------------------
doc.add_heading("9. Evaluation Metrics and Why", 1)
bullets([
    "**MAE (main metric):** average error in rupees. Easy to explain: \"on average we are off by X rupees\".",
    "**RMSE:** squares errors before averaging, so it punishes big mistakes more.",
    "**R²:** the share of price differences the model explains (1 = perfect, 0 = no better than the average).",
    "**MAPE:** average error as a percentage of the real price, fair across cheap and expensive cars.",
])

# --- 11. Before tuning ----------------------------------------------------------------------------
doc.add_heading("10. Results Before Tuning", 1)
paragraph("Default settings, same pipeline, 5-fold CV on the training set (mean ± standard deviation over the folds):")
table(["Model", "MAE (lakh)", "RMSE (lakh)", "R²", "MAPE"],
      [[r["Model"], mean_std(r, "MAE"), mean_std(r, "RMSE"), mean_std(r, "R2", 1),
        mean_std(r, "MAPE", 0.01, "%")] for _, r in before.iterrows()], [3.5, 3.4, 3.4, 3.1, 3.1])
figure("05_mae_before_tuning", "Cross-validated MAE before tuning, with the spread over the folds.", 13)
paragraph("Every real model beats the Dummy reference by a wide margin. R² is only about 0.4 because it is measured in "
          "rupees, where a few very expensive cars dominate. MAPE is high because of a few ads with suspicious prices "
          "(for example a 2-year-old Honda City at 7.6 lakh), which look like down-payment or typing mistakes.")

# --- 12. Tuning -----------------------------------------------------------------------------------
doc.add_heading("11. Hyperparameter Tuning", 1)
paragraph("GridSearchCV (every combination) for Ridge and KNN; RandomizedSearchCV (30 random combinations) for Random "
          "Forest and XGBoost. Same 5 folds and the same main score (MAE) as before.")
table(["Model", "Parameters searched (values)"], [
    ["Ridge", "alpha (0.001-100): penalty strength"],
    ["KNN", "n_neighbors (2-15): cars to average; weights (uniform, distance): closer cars count more"],
    ["Random Forest", "n_estimators (100-600), max_depth (None, 5, 10, 20), min_samples_leaf (1-5), "
                      "max_features (1.0, 0.5, 0.3, sqrt)"],
    ["XGBoost", "n_estimators (100-800), learning_rate (0.01-0.2), max_depth (2-6), min_child_weight (1-5), "
                "subsample (0.7-1), colsample_bytree (0.6-1)"],
    ["All four", "min_frequency (1, 2, 3, 5): ads a category needs to get its own column"],
], [3, 13.5])
table(["Model", "Best parameters", "CV MAE (lakh)", "Time (s)"],
      [[r["Model"], ", ".join(f"{k}={v}" for k, v in json.loads(r["best_params"]).items()), mean_std(r, "MAE"),
        r["search_seconds"]] for _, r in after.iterrows()], [2.8, 8.7, 3.2, 1.8])

# --- 13. Before vs after ---------------------------------------------------------------------------
doc.add_heading("12. Before vs After Tuning Comparison", 1)
table(["Model", "MAE before", "MAE after", "Improvement", "R² before", "R² after"],
      [[r["Model"], lakh(r["MAE_before_pkr"]), lakh(r["MAE_after_pkr"]),
        f"{lakh(r['Improvement_pkr'])} ({r['Improvement_pct']:.1f}%)", f"{r['R2_before']:.3f}", f"{r['R2_after']:.3f}"]
       for _, r in compare.iterrows()], [3.3, 2.5, 2.5, 3.4, 2.4, 2.4])
paragraph("MAE values are in lakh PKR (cross-validated on the training set).")
figure("06_before_after_tuning", "Cross-validated MAE before and after tuning (lower is better).", 14)
best = compare.set_index("Model").loc[meta["model_name"]]
paragraph(f"**Tuning improved every model.** {meta['model_name']} improved the most "
          f"({best['Improvement_pct']:.1f}%) and became the best model, mainly because rare car models now keep their "
          "own column. XGBoost is a close second; the gap between them is smaller than the spread between folds. We "
          "chose **Ridge** because it has the lowest MAE, our main metric, and it is also the simplest to explain.")

# --- 14. Final model ----------------------------------------------------------------------------------
doc.add_heading("13. Final Model and Test Results", 1)
paragraph(f"The tuned {meta['model_name']} pipeline was retrained on the whole training set and tested **once** on the "
          f"{int(test['Test cars'])} test cars.")
table(["Metric", "Test set", "Meaning"], [
    ["MAE", f"{lakh(test['MAE_pkr'])} lakh", "Average error in rupees"],
    ["RMSE", f"{lakh(test['RMSE_pkr'])} lakh", "Bigger than MAE: some cars have large errors"],
    ["R²", f"{test['R2']:.3f}", "Share of price differences explained"],
    ["MAPE", f"{test['MAPE_pct']:.1f}%", "Average percentage error"],
    ["Median % error", f"{test['Median_pct_error']:.1f}%", "Error for a typical car"],
    ["CV MAE (training)", f"{lakh(test['CV_MAE_pkr'])} lakh", "For comparison"],
], [4, 3.5, 9])
paragraph("The test score is a little better than the CV score. With only 58 test cars this depends on which cars "
          "land in the test set (it has fewer extreme luxury cars), so we expect something between the two on new cars.")
figure("07_test_predictions", "Predicted vs actual price, and residuals, on the test set (blue = Pakistan, orange = UAE).")

# --- 15. Limitations ------------------------------------------------------------------------------------
doc.add_heading("14. Error Analysis and Limitations", 1)
figure("08_error_analysis", "Test-set MAE by price segment, make, age, country and how common the model is.")
doc.add_heading("Where the model fails, and why", 2)
bullets([
    "**UAE cars:** MAPE 76% against 29% for Pakistani cars. Only 39 UAE training cars, mostly one of each model.",
    "**Rare models:** MAPE 57% for models with fewer than 5 training ads, against 24% for common models.",
    "**Luxury cars:** the biggest errors in rupees (26 lakh on average above 50 lakh); few examples and large price "
    "differences between versions.",
    "**Very old and very cheap cars:** small errors in rupees but the highest percentage errors; their price depends "
    "on condition, which we do not have.",
    "**Missing information:** engine size missing for 84% of cars, Motors.pk mileage is a range, and there is no "
    "condition, accident, owner or assembly (local/imported) data. So we compare Pakistan vs UAE instead of local "
    "vs imported.",
    "**Small dataset:** 288 cars, so every score has wide uncertainty.",
])
doc.add_heading("When not to trust a prediction", 2)
for rule in ("The make/model has fewer than 5 ads in the training data (counts are in model_metadata.json).",
             f"The year is outside {meta['training_ranges']['year'][0]}-{meta['training_ranges']['year'][1]}, or the "
             "mileage is above the highest training mileage.",
             "The predicted price is outside the training price range.",
             "The car is from the UAE: rough guide only."):
    doc.add_paragraph(rule, style="List Number")
paragraph("Also: the data shows **asking prices, not final selling prices**, and only covers ads online during our "
          "scraping period (December 2026). The model must be retrained as the market changes. predict.py prints these "
          "warnings automatically.")

# --- 16. Depreciation ------------------------------------------------------------------------------------
doc.add_heading("15. Depreciation Example", 1)
figure("09_depreciation", "Estimated value of three common Pakistani cars over the next five years.", 14)
paragraph("For a typical car of each model in our data, we added 1 year of age and 15,000 km per year. All three lose "
          "about 27% in 5 years. This is because Ridge works on log(price): one extra year removes the same "
          "**percentage** for every car. Real cars lose value at different speeds. **This is only an estimate based on "
          "today's asking prices**, not a forecast of the market.")

# --- 17. Deliverables ---------------------------------------------------------------------------------------
doc.add_heading("16. Deliverables Submitted", 1)
table(["What", "File"], [
    ["Training and tuning notebook", "notebooks/model_training_tuning.ipynb"],
    ["Saved final model (pipeline)", "models/final_price_model.joblib"],
    ["Model metadata", "models/model_metadata.json"],
    ["Before vs after tuning comparison", "results/tuning_comparison_before_after.csv"],
    ["Other results", "results/preprocessing_comparison.csv, results_before_tuning.csv, results_after_tuning.csv, "
                      "final_test_results.csv"],
    ["Prediction script", "src/modeling/predict.py"],
    ["Charts", "docs/figures/d2/"],
], [5.5, 11])

# --- 18. Next steps -------------------------------------------------------------------------------------------
doc.add_heading("17. Next Steps (Deliverable 3)", 1)
bullets([
    "**FastAPI backend** that loads final_price_model.joblib and returns a price with the trust warnings.",
    "**React frontend** where a user enters a car and sees the estimated price, warnings and charts.",
    "**Public deployment** of both parts.",
    "Keep adding permitted data: more cars, especially rare models and UAE cars, would improve the model the most.",
])

output = ROOT / "docs/Used_Car_Price_Intelligence_Deliverable2.docx"
doc.save(output)
print("Saved", output.name, "with", figure_number, "figures")

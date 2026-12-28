"""Creates the final project report (Word document) for Deliverable 3.

The numbers come from the dataset, results/ and models/model_metadata.json, and the public link from render.yaml.

Run:  python src/reports/build_final_report.py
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
FIGURES = ROOT / "docs/figures"
REPO = "https://github.com/Ahmed-a-hub/Used-car-price-estimator"
LAKH = 100_000
# The two public addresses are written once, in render.yaml: first the frontend, then the API.
APP_URL, API_URL = re.findall(r"https://[\w-]+\.onrender\.com", (ROOT / "render.yaml").read_text(encoding="utf-8"))

raw = pd.read_csv(ROOT / "dataset/raw/combined_raw.csv", dtype=str)
data = pd.read_csv(ROOT / "dataset/processed/used_cars_clean.csv")
cleaning = pd.read_csv(ROOT / "dataset/processed/cleaning_log.csv")
compare = pd.read_csv(ROOT / "results/tuning_comparison_before_after.csv")
test = pd.read_csv(ROOT / "results/final_test_results.csv").iloc[0]
meta = json.loads((ROOT / "models/model_metadata.json").read_text(encoding="utf-8"))
raw_counts, clean_counts = raw["source"].value_counts(), data["source"].value_counts()

doc = Document()


# --- Small helpers (same style as the earlier reports) -------------------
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


def figure(path, caption, width=16):
    """Add an image from docs/figures with a numbered caption."""
    global figure_number
    figure_number += 1
    doc.add_picture(str(FIGURES / f"{path}.png"), width=Cm(width))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[-1].paragraph_format.keep_with_next = True
    p = doc.add_paragraph(f"Figure {figure_number}: {caption}", style="Caption")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER


def lakh(value):
    return f"{value / LAKH:.2f}"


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
for name, size in (("Heading 1", 16), ("Heading 2", 13), ("Heading 3", 12), ("Title", 26)):
    style = doc.styles[name]
    style.font.size = Pt(size)
    # The template's blue is a theme colour, and Word prefers it over our black, so remove it first.
    # It is stored twice: in the heading style and in its linked "Heading Char" style.
    linked = next(x for x in doc.styles if x.name == f"{name} Char")
    for heading_style in (style, linked):
        for color in heading_style.element.rPr.findall(qn("w:color")):
            heading_style.element.rPr.remove(color)
        heading_style.font.color.rgb = RGBColor(0, 0, 0)
# The Title style also has a blue line below the text.
title_border = doc.styles["Title"].element.pPr.find(qn("w:pBdr"))
if title_border is not None:
    doc.styles["Title"].element.pPr.remove(title_border)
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
for _ in range(4):
    doc.add_paragraph()
title = doc.add_paragraph("Used Car Price Intelligence & Market Analytics System", style="Title")
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
for text, size, bold in (
    ("Multi-source used-car price estimation, depreciation and market analysis", 14, False),
    ("", 12, False),
    ("CS4135 Data Science Technologies", 14, True),
    ("Final Project Report", 14, False),
    ("", 12, False),
    ("Group members", 12, True),
    ("M. Ahmed Nadeem (F2024065350)", 12, False),
    ("M. Nouman Altaf (F2024065322)", 12, False),
    ("Rana Abdullah (F2024065244)", 12, False),
    ("", 12, False),
    ("Public application", 11, True),
    (APP_URL, 11, False),
    ("Source code", 11, True),
    (REPO, 11, False),
    ("", 12, False),
    (f"{date.today():%d %B %Y}", 11, False),
):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(size)
doc.add_page_break()

# --- 2. Members ----------------------------------------------------------------
doc.add_heading("1. Group Members and Roles", 1)
table(["Member", "Role", "Deliverable 1", "Deliverable 2", "Deliverable 3"], [
    ["M. Ahmed Nadeem (F2024065350)", "Team lead & backend engineer",
     "Repository, robots.txt check, Motors.pk scraper, merging the sources",
     "Data loading, train/test split, saved model, prediction script",
     "FastAPI backend, model loading, deployment, README"],
    ["M. Nouman Altaf (F2024065322)", "ML integration lead",
     "CarSwitch scraper, cleaning notebook, clean dataset",
     "Feature selection, training, tuning, model comparison",
     "Prediction logic, input validation, warnings, insights data, API tests"],
    ["Rana Abdullah (F2024065244)", "Frontend & documentation lead",
     "EDA notebook, charts, data dictionary, report",
     "Metrics, error analysis, limitations, charts, report",
     "React frontend, charts, About page, final report, slides"],
], [3.2, 2.9, 3.5, 3.4, 3.5])

# --- 3. Abstract ---------------------------------------------------------------
doc.add_heading("2. Abstract", 1)
paragraph(f"It is hard to know the fair price of a used car. We collected {len(raw)} used-car ads from Motors.pk "
          f"(Pakistan) and CarSwitch (UAE), cleaned them to {len(data)} ads, and studied what affects the price. We "
          "compared four regression models with cross-validation and tuned them. Tuned Ridge Regression was the best, "
          f"with an average error (MAE) of {lakh(test['MAE_pkr'])} lakh PKR and R² {test['R2']:.2f} on "
          f"{int(test['Test cars'])} unseen cars. A web application with a FastAPI backend and a React frontend lets "
          "anyone estimate a price, see a 5-year depreciation estimate and explore the market charts. The dataset is "
          "small, so the application shows a confidence level and clear warnings with every estimate.")

# --- 4. Introduction --------------------------------------------------------------
doc.add_heading("3. Introduction, Problem Statement and Target Users", 1)
paragraph("Two similar cars can have very different asking prices. Buyers and sellers often depend on guesses or on "
          "a dealer. Our system learns from real ads and answers a simple question: **what is a reasonable asking "
          "price for this car?**")
bullets(["**Buyers** can check if an asking price is too high.",
         "**Sellers** can choose a realistic price.",
         "**Small car dealers** can see which cars are common and how value falls with age."])

doc.add_heading("4. Why the Problem Is Difficult", 1)
bullets([
    "**Permission:** the largest Pakistani car websites do not allow automated collection.",
    "**Two markets:** Pakistan and the UAE have different taxes, import rules and currencies.",
    "**Messy text:** prices such as \"Rs- 1,200,000 /- ≈ 12.0 Lacs\", mileage ranges, and many spellings of a make.",
    "**Skewed prices:** most cars are cheap and a few are very expensive.",
    "**Many rare models:** most models have only one or two ads.",
    "**Missing facts:** condition, accidents, import year and auction grade are not in the data.",
])

# --- 5. Data collection -----------------------------------------------------------
doc.add_heading("5. Data Collection", 1)
table(["Source", "Country", "Raw ads", "Clean ads"], [
    ["Motors.pk", "Pakistan", raw_counts["motorspk"], clean_counts["motorspk"]],
    ["CarSwitch", "United Arab Emirates", raw_counts["carswitch"], clean_counts["carswitch"]],
    ["Total", "", len(raw), len(data)],
], [5, 5.5, 3, 3])
paragraph(f"**The course asks for 2,500 records. We have {len(data)}, so this requirement is not met.** We did not "
          "invent or copy data to fill the gap.")
doc.add_heading("Permission: robots.txt and Terms of Service", 2)
bullets([
    "Our first plan was PakWheels and OLX. PakWheels' terms forbid automated access, and OLX refused our scraper "
    "(HTTP 401). We respected this and used other sites.",
    "We checked robots.txt before opening any page, and read the terms of both sites. We found no rule against "
    "automated access, but this is not the same as written permission.",
    "CarSwitch stopped answering our scraper (HTTP 202). We tried once more at a slower speed, it stopped again, and "
    "we ended the collection there.",
])
doc.add_heading("Scraping method", 2)
bullets([
    "**Motors.pk:** we listed the ads with the address behind the site's \"Next\" button and read the details box of "
    "each ad.",
    "**CarSwitch:** we found the ads in the public sitemap and read the schema.org data inside each page.",
    "One request at a time, with a random wait of 3 to 6 seconds (9 to 12 for CarSwitch), and a log of every request.",
    "**No personal data:** no seller names, phone numbers, emails, exact addresses or profile links.",
])

# --- 6. Cleaning ------------------------------------------------------------------
doc.add_heading("6. Data Cleaning", 1)
table(["Problem", "Decision", "Why"], [
    ["Price is text", "Use the exact number, not the rounded \"Lacs\" number", "More precise"],
    ["Two currencies", "Convert AED to PKR at one fixed rate (75.2466, 18 December 2026)", "One unit for both countries"],
    ["Mileage is a range (Motors.pk)", "Use the middle and mark it as an estimate", "Fairest single guess"],
    ["Different spellings", "One spelling for each make, city and colour", "Correct groups"],
    ["Missing text values", "Write \"Unknown\"", "The rest of the ad is still useful"],
    ["Missing engine size", "Fill from the same model in the same country, otherwise leave it empty",
     "Do not invent values"],
], [4.2, 7.3, 5])
paragraph("Steps that could remove ads:")
table(["Step", "Before", "After", "Removed", "Reason"], cleaning.values.tolist(), [5, 1.7, 1.7, 2, 6.1])

# --- 7. EDA -----------------------------------------------------------------------
doc.add_heading("7. Exploratory Data Analysis", 1)
pk, uae = (data[data["country"] == name] for name in ("Pakistan", "UAE"))
bullets([
    f"The median asking price is **{pk['price_lakh'].median():.1f} lakh** in Pakistan and "
    f"**{uae['price_lakh'].median():.1f} lakh** in the UAE.",
    "**Age has the strongest link with price** (Spearman correlation −0.70 in Pakistan and −0.77 in the UAE).",
    "Mileage has a weak link in Pakistan (−0.12), probably because Motors.pk shows only wide ranges. In the UAE it is "
    "−0.68.",
    "Suzuki, Honda and Toyota are the most common makes in Pakistan.",
])
figure("01_price_distribution", "Most cars are cheap and a few are very expensive. A log scale balances the shape.")
figure("03_price_vs_age", "Older cars are cheaper in both countries. The black line is the median.")
figure("08_correlation", "Spearman correlation between price, age, mileage and engine size.")
doc.add_heading("Outlier treatment", 2)
paragraph("The IQR rule, applied to each country separately, flagged 14 prices in Pakistan and 4 in the UAE. **We kept "
          "them**, because expensive luxury and nearly new cars are real. To limit their effect we use medians, and "
          "the model learns log(price).")

# --- 8. Model ------------------------------------------------------------------------
doc.add_heading("8. Model Training and Tuning", 1)
paragraph("This is a **regression** problem: the model predicts the asking price in rupees. The models learn log(price), "
          "so a 10% mistake counts the same for a cheap and an expensive car.")
doc.add_heading("Features", 2)
paragraph(f"The model uses {len(meta['features'])} features: " + ", ".join(meta["features"]) + ".")
doc.add_heading("Preventing data leakage", 2)
bullets([
    "We removed price_lakh, price_local and currency, because they are the price in another form.",
    f"We split the data **before** any fitting: {meta['train_rows']} training cars and {meta['test_rows']} test cars, "
    "with the same share of UAE cars in both.",
    "Filling missing values, scaling and one-hot encoding are inside one scikit-learn Pipeline, so in cross-validation "
    "they learn from the training folds only.",
    "The test set was used once, at the end.",
])
doc.add_heading("Models compared", 2)
bullets([
    "**Dummy:** always predicts the average price. A reference that real models must beat.",
    "**Ridge Regression:** a weighted sum of the features, with a penalty that keeps the weights small.",
    "**KNN:** the average price of the most similar cars.",
    "**Random Forest:** the average of many decision trees.",
    "**XGBoost:** trees built one after another, each correcting the ones before.",
])
doc.add_heading("Metrics and why we chose them", 2)
bullets([
    "**MAE (main metric):** the average error in rupees. It is easy to explain.",
    "**RMSE:** gives more weight to big mistakes.",
    "**R²:** the share of price differences the model explains.",
    "**MAPE:** the average error in percent, useful for comparing cheap and expensive cars.",
])
doc.add_heading("Before and after tuning", 2)
table(["Model", "MAE before", "MAE after", "Improvement", "R² before", "R² after"],
      [[r["Model"], lakh(r["MAE_before_pkr"]), lakh(r["MAE_after_pkr"]), f"{r['Improvement_pct']:.1f}%",
        f"{r['R2_before']:.3f}", f"{r['R2_after']:.3f}"] for _, r in compare.iterrows()],
      [3.5, 2.6, 2.6, 2.8, 2.5, 2.5])
paragraph("MAE is in lakh PKR, from 5-fold cross-validation on the training cars. Tuning improved every model. Ridge "
          "had the lowest MAE and is the simplest to explain, so we chose it. XGBoost was very close.")
figure("d2/06_before_after_tuning", "Cross-validated MAE before and after tuning (lower is better).", 13)
doc.add_heading("Final test results", 2)
table(["Metric", "Result", "Meaning"], [
    ["MAE", f"{lakh(test['MAE_pkr'])} lakh PKR", "Average error"],
    ["RMSE", f"{lakh(test['RMSE_pkr'])} lakh PKR", "Higher than MAE: a few cars have large errors"],
    ["R²", f"{test['R2']:.3f}", "Share of price differences explained"],
    ["MAPE", f"{test['MAPE_pct']:.1f}%", "Average error in percent"],
    ["Median error", f"{test['Median_pct_error']:.1f}%", "Error for a typical car"],
], [3.5, 4, 9])
paragraph(f"The test MAE is better than the cross-validation MAE ({lakh(test['CV_MAE_pkr'])} lakh). With only "
          f"{int(test['Test cars'])} test cars this is partly luck, so the real error is probably between the two.")
figure("d2/07_test_predictions", "Predicted and actual prices on the test set (blue = Pakistan, orange = UAE).")

# --- 9. Architecture ----------------------------------------------------------------------
doc.add_heading("9. System Architecture", 1)
table(["1. React frontend", "2. FastAPI backend", "3. Saved files"], [
    ["Pages, forms and charts. Checks the input, then sends it as JSON.",
     "Checks the input again, asks the model for a price and adds warnings.",
     "final_price_model.joblib (model), model_metadata.json (known values and limits), insights.json (chart data)"],
], [5.5, 5.5, 5.5])
paragraph("A request goes from left to right and the answer comes back the same way. The model is loaded once, when "
          "the backend starts. It is never trained on the server.")
doc.add_heading("API endpoints", 2)
table(["Endpoint", "What it does"], [
    ["GET /api/health", "Shows that the server is running"],
    ["GET /api/options", "Dropdown values (makes, models, cities and so on) and number limits"],
    ["POST /api/predict", "Estimated price, price range, confidence level and warnings"],
    ["POST /api/depreciation", "Estimated value now and after 1 to 5 years"],
    ["GET /api/insights", "Numbers for the charts and the model results"],
], [5, 11.5])
paragraph("**Technology:** Python, FastAPI, Pydantic, scikit-learn and pandas for the backend; React, Vite, React "
          "Router, Axios and Recharts for the frontend. Backend versions are pinned, because the saved model needs the "
          f"same scikit-learn version ({meta['sklearn_version']}).")

# --- 10. Features ---------------------------------------------------------------------------
doc.add_heading("10. Application Features", 1)
for heading, text, image, caption in (
    ("Home", "Explains what the app does, links to the three main features and shows the key numbers.",
     "home", "Home page."),
    ("Price Estimator", "The user enters a car and gets the estimated price, a price range (estimate ± test MAE), a "
     "confidence level and warnings. The highest level is \"Medium\", because our dataset is small.",
     "estimator", "Price Estimator with a valid car."),
    ("Depreciation", "Shows the estimated value over 5 years: each year the car is one year older and has 15,000 km "
     "more. It is not a forecast of the market.", "depreciation", "Depreciation chart and table."),
    ("Market Insights", "Charts of price by make, age, fuel and gearbox, the top cities and models, ads per month (UAE "
     "only) and the tuning comparison. Each chart has a caption and a table.", "insights", "Market Insights page (top part)."),
    ("About: Data & Limitations", "Explains where the data came from, how the model works, when not to trust it and who "
     "made it.", "about", "About page (top part)."),
):
    doc.add_heading(heading, 2)
    paragraph(text)
    figure(f"d3/{image}", caption, 14.5)

# --- 11. Validation ----------------------------------------------------------------------------
doc.add_heading("11. Input Validation and Error Handling", 1)
paragraph("Every input is checked **twice**: in the browser for quick feedback, and in the backend because a request "
          "can be sent without our website.")
table(["Situation", "What happens"], [
    ["Required field is empty", "Message beside the field, for example \"Year is required.\" The API returns HTTP 422."],
    ["Wrong value (year 2050, negative mileage, text in a number field)", "Message with the allowed limits. HTTP 422."],
    ["Unknown make, model or city", "The API asks the user to choose from the list. HTTP 422."],
    ["Optional field is empty", "Engine size is filled by the model's KNN imputer. City and colour get the most common "
     "value. The app tells the user."],
    ["Rare, luxury, imported or UAE car", "The estimate is shown with warnings and a lower confidence level."],
    ["Backend is asleep or offline", "\"The server may be waking up\" message. The page never goes blank."],
    ["Unexpected error in the backend", "Simple message with HTTP 500. Details are only in the server log."],
], [6, 10.5])
figure("d3/invalid_input", "Invalid input: each wrong field has its own message and the app keeps working.", 14.5)
paragraph("Automated API tests (pytest) cover valid, missing, wrong and empty input, the warnings, and every make and "
          "model in the dropdowns.")

# --- 12. Deployment ------------------------------------------------------------------------------
doc.add_heading("12. Deployment", 1)
paragraph("The project is set up for **Render**. The file render.yaml describes both services, so Render can build "
          "them directly from GitHub.")
table(["Part", "Render service", "Public link"], [
    ["Frontend", "Static Site", APP_URL],
    ["Backend", "Web Service (Python)", f"{API_URL}/api/health"],
], [3, 4.5, 9])
paragraph("**Cold start:** a free Render web service sleeps when nobody uses it. The first request can then take up to "
          "about a minute. The app tells the user to wait.")

# --- 13. Limitations -------------------------------------------------------------------------------
doc.add_heading("13. Limitations and When Not to Trust the Model", 1)
bullets([
    f"**Small dataset:** only {len(data)} ads, and most models have fewer than 5.",
    "**Asking prices, not selling prices.** The final price is often lower.",
    "**One short collection period** (December 2026). The model does not know about later price changes.",
    "**UAE cars:** 76% average error, against 29% for Pakistani cars.",
    "**Rare models:** 57% average error, against 24% for common models.",
    "**Luxury and imported cars:** few examples; import year and auction grade are unknown.",
    "**Very old cars and very high mileage:** few or no examples.",
    "**Cheap cars:** an average error of 10 lakh is large compared with their price.",
    "**Engine size:** no Pakistani ad shows it, so the model learned its effect from UAE cars only.",
    "**City and colour:** the model gives some cities and colours too much effect. The same 2018 Corolla is estimated "
    "about 29% higher in Lahore than in Karachi, and the effect of cities with 1 or 2 ads is even less reliable. The "
    "app warns when a city or colour has fewer than 5 ads.",
    "**Price range:** it is the average test error, not a guarantee. The real price can be outside it.",
])

# --- 14. Conclusion --------------------------------------------------------------------------------
doc.add_heading("14. Conclusion and Future Work", 1)
paragraph("We built a complete data science project: permitted data collection, cleaning, analysis, model comparison "
          "and a web application. The model gives a useful first estimate for common Pakistani cars. For rare, luxury "
          "and UAE cars it is only a rough guide, and the application says so.")
bullets([
    "Get written permission from a large website, or a new permitted source, to reach at least 2,500 ads.",
    "Add condition, import year, auction grade and engine size.",
    "Collect data regularly and retrain, so that prices stay current and real trends can be studied.",
    "Replace the fixed price range with one that depends on the car.",
])

# --- 15. References --------------------------------------------------------------------------------
doc.add_heading("15. References", 1)
for line in (
    "Motors.pk, used-car ads. https://www.motors.pk",
    "CarSwitch, used-car ads. https://carswitch.com",
    "Rates By Exchange Rate API. https://www.exchangerate-api.com",
    "scikit-learn. https://scikit-learn.org",
    "XGBoost. https://xgboost.readthedocs.io",
    "pandas. https://pandas.pydata.org",
    "FastAPI. https://fastapi.tiangolo.com",
    "Pydantic. https://docs.pydantic.dev",
    "React. https://react.dev",
    "Vite. https://vite.dev",
    "Recharts. https://recharts.github.io",
    "Render documentation. https://render.com/docs",
):
    doc.add_paragraph(line, style="List Number")

output = ROOT / "docs/Used_Car_Price_Intelligence_Final_Report.docx"
doc.save(output)
print("Saved", output.name, "with", figure_number, "figures. Public link:", APP_URL)

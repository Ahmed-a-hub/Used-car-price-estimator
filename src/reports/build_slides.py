"""Creates the presentation (14 slides) for Deliverable 3.

Run:  python src/reports/build_slides.py
"""
import re
from pathlib import Path

import pandas as pd
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[2]
FIGURES = ROOT / "docs/figures"
REPO = "github.com/Ahmed-a-hub/Used-car-price-estimator"
APP_URL = re.search(r"https://[\w-]+\.onrender\.com", (ROOT / "render.yaml").read_text(encoding="utf-8")).group()
BLACK, GREY, WHITE = RGBColor(0, 0, 0), RGBColor(0x55, 0x55, 0x55), RGBColor(255, 255, 255)
AHMED, NOUMAN, RANA = ("M. Ahmed Nadeem (F2024065350)", "M. Nouman Altaf (F2024065322)",
                       "Rana Abdullah (F2024065244)")

compare = pd.read_csv(ROOT / "results/tuning_comparison_before_after.csv")
test = pd.read_csv(ROOT / "results/final_test_results.csv").iloc[0]
lakh = lambda value: f"{value / 100_000:.1f}"

deck = Presentation()
deck.slide_width, deck.slide_height = Inches(13.333), Inches(7.5)


def add_slide(title, speaker):
    """A slide with a black title. The speaker's name goes into the notes and the bottom line."""
    page = deck.slides.add_slide(deck.slide_layouts[5])  # layout 5 = "Title Only"
    box = page.shapes.title
    box.left, box.top, box.width, box.height = Inches(0.7), Inches(0.4), Inches(11.9), Inches(0.9)
    box.text_frame.text = title
    write_style(box.text_frame.paragraphs[0], 34, bold=True)
    add_text(page, [f"{len(deck.slides)}   |   {speaker}"], 0.7, 6.95, 11.9, 0.35, size=12, color=GREY)
    page.notes_slide.notes_text_frame.text = f"Speaker: {speaker}"
    return page


def write_style(paragraph, size, bold=False, color=BLACK):
    paragraph.alignment = 1  # left
    for run in paragraph.runs:
        run.font.size, run.font.bold, run.font.name, run.font.color.rgb = Pt(size), bold, "Calibri", color


def add_text(page, lines, left, top, width, height, size=22, bullet=False, bold=False, color=BLACK):
    frame = page.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height)).text_frame
    frame.word_wrap = True
    for i, line in enumerate(lines):
        paragraph = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
        paragraph.text = f"•  {line}" if bullet else line
        paragraph.space_after = Pt(12 if bullet else 4)
        write_style(paragraph, size, bold, color)


def add_image(page, name, left, top, width, height):
    """Put an image in the middle of a box without changing its proportions."""
    path = FIGURES / f"{name}.png"
    w, h = Image.open(path).size
    scale = min(width / w, height / h)
    page.shapes.add_picture(str(path), Inches(left + (width - w * scale) / 2), Inches(top + (height - h * scale) / 2),
                            Inches(w * scale), Inches(h * scale))


def add_table(page, rows, left, top, widths, size=18):
    table = page.shapes.add_table(len(rows), len(rows[0]), Inches(left), Inches(top), Inches(sum(widths)),
                                  Inches(0.5 * len(rows))).table
    for column, width in enumerate(widths):
        table.columns[column].width = Inches(width)
    for r, row in enumerate(rows):
        for c, value in enumerate(row):
            cell = table.cell(r, c)
            cell.text = str(value)
            cell.fill.solid()
            cell.fill.fore_color.rgb = BLACK if r == 0 else (RGBColor(0xF2, 0xF2, 0xF2) if r % 2 == 0 else WHITE)
            for paragraph in cell.text_frame.paragraphs:
                write_style(paragraph, size, bold=r == 0, color=WHITE if r == 0 else BLACK)


# 1
page = add_slide("Used Car Price Intelligence & Market Analytics System", AHMED)
add_text(page, ["CS4135 Data Science Technologies: Final Project"], 0.7, 1.6, 11.9, 0.6, size=24)
add_text(page, ["Group members"], 0.7, 2.9, 11.9, 0.5, size=22, bold=True)
add_text(page, ["M. Ahmed Nadeem (F2024065350)", "M. Nouman Altaf (F2024065322)", "Rana Abdullah (F2024065244)"],
         0.7, 3.4, 11.9, 1.6, size=22)
add_text(page, [APP_URL, REPO], 0.7, 5.5, 11.9, 0.9, size=18, color=GREY)

# 2
page = add_slide("The problem and our users", AHMED)
add_text(page, ["Two similar used cars can have very different asking prices",
                "Buyers: is this price too high?",
                "Sellers: what is a realistic price?",
                "Small dealers: how does value fall with age?",
                "Our answer: an estimate, a range and honest warnings"], 0.7, 1.6, 11.9, 5, size=26, bullet=True)

# 3
page = add_slide("Why it is difficult", AHMED)
add_text(page, ["Large Pakistani car sites do not allow scraping",
                "Two markets with different taxes and currencies",
                "Messy text: \"Rs- 1,200,000 /- ≈ 12.0 Lacs\"",
                "Most models have only one or two ads",
                "Condition, accidents and import year are not in the data"], 0.7, 1.6, 11.9, 5, size=26, bullet=True)

# 4
page = add_slide("Data sources and scraping", AHMED)
add_table(page, [["Source", "Country", "Clean ads"], ["Motors.pk", "Pakistan", 239], ["CarSwitch", "UAE", 49],
                 ["Total", "", 288]], 0.7, 1.6, [2.2, 1.8, 1.6])
add_text(page, ["PakWheels forbids scraping and OLX refused it, so we did not use them",
                "We checked robots.txt and waited between requests",
                "No names, phone numbers or emails stored",
                "Course target is 2,500 ads: we did not reach it"], 6.8, 1.55, 5.9, 5, size=22, bullet=True)

# 5
page = add_slide("Cleaning: from 326 to 288 ads", NOUMAN)
add_table(page, [["Problem", "What we did"],
                 ["Price written as text", "Used the exact number"],
                 ["AED and PKR", "One fixed rate (1 AED = 75.2466 PKR)"],
                 ["Mileage shown as a range", "Used the middle, marked as an estimate"],
                 ["Repeated cars", "Removed 2"],
                 ["No price, make, model or year", "Removed 36: we do not guess basic facts"]], 0.7, 1.7, [4.6, 7.2], size=20)

# 6
page = add_slide("What the data shows", RANA)
add_image(page, "01_price_distribution", 0.5, 1.4, 6.1, 4.2)
add_image(page, "03_price_vs_age", 6.8, 1.4, 6.1, 4.2)
add_text(page, ["Most cars are cheap, a few are very expensive",
                "Older cars are cheaper: age has the strongest link with price"], 0.7, 5.65, 11.9, 1.2, size=20, bullet=True)

# 7
page = add_slide("Features and leakage prevention", NOUMAN)
add_text(page, ["11 features: age, mileage, engine, make, model, city and others",
                "Removed price_lakh, price_local and currency: they reveal the price",
                "Split first: 230 training cars, 58 test cars",
                "Filling, scaling and encoding are inside one pipeline",
                "The test set was used only once"], 0.7, 1.6, 11.9, 5, size=26, bullet=True)

# 8
page = add_slide("Models compared", NOUMAN)
add_table(page, [["Model", "Simple idea"],
                 ["Dummy", "Always the average price (reference)"],
                 ["Ridge", "Weighted sum of the features, weights kept small"],
                 ["KNN", "Average price of the most similar cars"],
                 ["Random Forest", "Average of many decision trees"],
                 ["XGBoost", "Trees that correct the trees before them"]], 0.7, 1.6, [3.2, 8.6], size=20)
add_text(page, ["Main metric: MAE, the average error in rupees. We also report RMSE, R² and MAPE."],
         0.7, 5.4, 11.9, 1, size=20)

# 9
page = add_slide("Tuning improved every model", NOUMAN)
add_table(page, [["Model", "Before", "After", "Better by"]]
          + [[r["Model"], lakh(r["MAE_before_pkr"]), lakh(r["MAE_after_pkr"]), f"{r['Improvement_pct']:.1f}%"]
             for _, r in compare.iterrows()], 0.7, 1.7, [2.1, 1.1, 1.1, 1.4])
add_text(page, ["MAE in lakh PKR, 5-fold cross-validation. Lower is better."], 0.7, 4.5, 5.7, 1, size=18, color=GREY)
add_image(page, "d2/06_before_after_tuning", 6.7, 1.5, 6.2, 5)

# 10
page = add_slide(f"Final model: Ridge, average error {lakh(test['MAE_pkr'])} lakh", NOUMAN)
add_table(page, [["Test metric", "Result"], ["MAE", f"{lakh(test['MAE_pkr'])} lakh"],
                 ["RMSE", f"{lakh(test['RMSE_pkr'])} lakh"], ["R²", f"{test['R2']:.2f}"],
                 ["Median error", f"{test['Median_pct_error']:.0f}%"]], 0.7, 1.7, [2.4, 2.2])
add_text(page, ["58 unseen cars. A small test set, so the score can change with other cars."], 0.7, 4.5, 4.8, 1.2, size=18,
         color=GREY)
add_image(page, "d2/07_test_predictions", 5.7, 1.5, 7.2, 4.8)

# 11
page = add_slide("System architecture", AHMED)
for i, (name, text) in enumerate((("React frontend", "Forms, checks and charts"),
                                  ("FastAPI backend", "Checks again, predicts, adds warnings"),
                                  ("Saved files", "Ridge model, metadata, chart data"))):
    left = 0.7 + i * 4.2
    box = page.shapes.add_shape(1, Inches(left), Inches(1.8), Inches(3.5), Inches(1.9))  # 1 = rectangle
    box.fill.solid()
    box.fill.fore_color.rgb = RGBColor(0xF2, 0xF2, 0xF2)
    box.line.color.rgb = BLACK
    add_text(page, [name], left + 0.1, 1.95, 3.3, 0.5, size=22, bold=True)
    add_text(page, [text], left + 0.1, 2.5, 3.3, 1, size=18)
    if i < 2:
        add_text(page, ["→"], left + 3.55, 2.35, 0.6, 0.7, size=32)
add_text(page, ["The model is loaded once and never trained on the server",
                "Every input is checked in the browser and in the backend",
                "render.yaml describes both services for Render"], 0.7, 4.3, 11.9, 2.4, size=22, bullet=True)

# 12
page = add_slide("Live demo", RANA)
add_text(page, [APP_URL], 0.7, 1.4, 5.6, 0.6, size=20, bold=True)
add_text(page, ["Estimate a common car", "Try a rare car and read the warnings", "Enter wrong values: no crash",
                "See 5 years of depreciation", "Explore the market charts"], 0.7, 2.2, 5.4, 4.5, size=22, bullet=True)
add_image(page, "d3/estimator", 6.3, 1.4, 6.6, 5.2)

# 13
page = add_slide("Limitations: when not to trust it", RANA)
add_text(page, ["Only 288 ads, from one short period",
                "Asking prices, not selling prices",
                "UAE cars: 76% average error (Pakistan: 29%)",
                "Rare, luxury, imported and very old cars",
                "City and colour effects are sometimes too large"], 0.7, 1.6, 11.9, 5, size=26, bullet=True)

# 14
page = add_slide("Conclusion and team contributions", AHMED)
add_text(page, ["A useful first estimate for common Pakistani cars, with honest warnings",
                "Next: more permitted data, car condition and import year"], 0.7, 1.5, 11.9, 1.4, size=22, bullet=True)
add_table(page, [["Member", "Main work"],
                 ["M. Ahmed Nadeem (F2024065350)", "Repository, Motors.pk scraper, saved model, backend, deployment"],
                 ["M. Nouman Altaf (F2024065322)", "CarSwitch scraper, cleaning, training and tuning, validation, tests"],
                 ["Rana Abdullah (F2024065244)", "EDA, error analysis, frontend, charts, report, slides"]],
          0.7, 3.2, [4.4, 7.5], size=18)
add_text(page, ["Thank you. Questions?"], 0.7, 5.9, 11.9, 0.6, size=24, bold=True)

output = ROOT / "docs/presentation/Used_Car_Price_Intelligence_Presentation.pptx"
output.parent.mkdir(exist_ok=True)
deck.save(output)
print("Saved", output.name, "with", len(deck.slides), "slides")

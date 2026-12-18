"""Creates the Word document for Deliverable 1.

Every number comes from the dataset files, so after collecting more data you
only need to run the notebooks again and then this script.

Run:  python src/reports/build_report.py
"""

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
FIGURES = ROOT / "docs" / "figures"
REPO = "https://github.com/Ahmed-a-hub/Used-car-price-estimator"
TARGET_ROWS = 2500

raw = pd.read_csv(ROOT / "dataset/raw/combined_raw.csv", dtype=str)
clean = pd.read_csv(ROOT / "dataset/processed/used_cars_clean.csv", dtype=str)
decisions = pd.read_csv(ROOT / "dataset/processed/cleaning_log.csv")
iqr = pd.read_csv(FIGURES / "iqr_results.csv")
findings = (FIGURES / "key_findings.txt").read_text(encoding="utf-8").splitlines()

doc = Document()


# --- Small helpers -----------------------------------------------------------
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
        shade(cell, "1B4F8A")
    # Repeat the header row if the table continues on the next page.
    repeat = OxmlElement("w:tblHeader")
    repeat.set(qn("w:val"), "true")
    t.rows[0]._tr.get_or_add_trPr().append(repeat)
    for row in rows:
        new_row = t.add_row()
        no_split = OxmlElement("w:cantSplit")
        new_row._tr.get_or_add_trPr().append(no_split)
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


def markdown_table(path, heading):
    """Read the first table after a heading in one of our .md files."""
    text = path.read_text(encoding="utf-8").split(heading, 1)[1]
    lines = []
    for line in text.splitlines():
        if line.startswith("|"):
            lines.append([c.strip().replace("`", "").replace("**", "") for c in line.strip().strip("|").split("|")])
        elif lines:
            break
    return lines[0], lines[2:]  # line 1 is the |---| line


figure_number = 0


def figure(name, caption):
    global figure_number
    path = FIGURES / f"{name}.png"
    if not path.exists():
        return
    figure_number += 1
    doc.add_picture(str(path), width=Cm(16))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.paragraphs[-1].paragraph_format.keep_with_next = True
    p = doc.add_paragraph(f"Figure {figure_number}: {caption}", style="Caption")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER


# --- Page and text style -----------------------------------------------------
section = doc.sections[0]
section.page_width, section.page_height = Cm(21), Cm(29.7)
section.left_margin = section.right_margin = Cm(2.2)
section.top_margin = section.bottom_margin = Cm(2.2)
# Use one font everywhere (Word's default template mixes two).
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
    style.font.color.rgb = RGBColor(0x1B, 0x4F, 0x8A)
doc.styles["Caption"].font.color.rgb = RGBColor(0x55, 0x55, 0x55)
doc.styles["Caption"].font.size = Pt(9.5)

# Page number in the footer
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

# --- 1. Cover page -----------------------------------------------------------
for _ in range(5):
    doc.add_paragraph()
for text, size, bold in (
    ("Used Car Price Intelligence & Market Analytics System", 26, True),
    ("Multi-source used-car price estimation, depreciation and market analysis", 14, False),
    ("", 12, False),
    ("CS4135 Data Science Technologies", 14, True),
    ("Deliverable 1: Data Collection and EDA", 14, False),
    ("", 12, False),
    ("Group members", 12, True),
    ("M. Ahmed Nadeem", 12, False),
    ("M. Nouman Altaf", 12, False),
    ("Rana Abdullah", 12, False),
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
        r.font.color.rgb = RGBColor(0x1B, 0x4F, 0x8A)
doc.add_page_break()

# --- Status note, only while we have too few rows ----------------------------
if len(clean) < TARGET_ROWS:
    doc.add_heading("Status of the Data", 1)
    paragraph(
        f"**This is an interim version.** The clean dataset has **{len(clean):,} real ads**. The course asks for at "
        f"least {TARGET_ROWS:,}, so **the record requirement is not met yet**. The scrapers, cleaning steps and "
        "analysis work and were run on real ads. No data was invented or copied to increase the number."
    )
    paragraph("Why we have fewer ads: the largest Pakistani sites do not allow scraping in their terms, Motors.pk is "
              "small, and CarSwitch stopped answering our scraper. Section 4 gives the details. The results below "
              "are early results and can change when more data is added.")

# --- 2. Members --------------------------------------------------------------
doc.add_heading("1. Group Members and Roles", 1)
table(["Member and role", "Deliverable 1", "Planned for Deliverables 2 and 3"], [
    ["M. Ahmed Nadeem\nTeam lead & data engineer",
     "GitHub repository, robots.txt check, Motors.pk scraper, merging the two sources",
     "Python backend (FastAPI) and deployment"],
    ["M. Nouman Altaf\nData cleaning lead",
     "CarSwitch scraper, cleaning notebook, clean dataset",
     "Feature selection, model training and tuning"],
    ["Rana Abdullah\nEDA & documentation lead",
     "EDA notebook, charts, data dictionary, reports",
     "React frontend and charts"],
], [4.5, 6.5, 5.5])

# --- 3. Problem --------------------------------------------------------------
doc.add_heading("2. Problem Statement and Target Users", 1)
paragraph("It is hard to know the fair price of a used car. Two similar cars can have very different asking prices, "
          "and buyers and sellers often depend on guesses or on a dealer. Our system will collect real ads, study "
          "how age, mileage and other details affect the price, and estimate a fair price with a clear explanation.")
bullets(["**Buyers** want to know if an asking price is too high.",
         "**Sellers** want to choose a realistic price.",
         "**Small car dealers** want to know which cars keep their value."])

doc.add_heading("3. Why the Problem Is Difficult", 1)
bullets([
    "**Two sources:** the websites have different layouts, fields and currencies.",
    "**Two markets:** taxes and import rules differ, so UAE and Pakistani prices cannot simply be mixed.",
    "**Messy text:** prices look like “Rs- 1,200,000 /- ≈ 12.0 Lacs”, mileage can be a range such as “75,000 to "
    "100,000 KM”, and one make can have several spellings.",
    "**Duplicates:** the same car can be posted more than once.",
    "**Time:** ads have dates, and sold cars disappear, so we only see ads that are still online.",
])

# --- 4. Sources --------------------------------------------------------------
doc.add_heading("4. Data Sources and Permissions", 1)
sources_md = ROOT / "docs" / "data_sources.md"
doc.add_heading("What we use", 2)
headers, rows = markdown_table(sources_md, "## Sources")
table(headers, rows, [4, 2.8, 4.9, 4.8])
doc.add_heading("Sites we did not use", 2)
paragraph("Our first plan was PakWheels and OLX Pakistan. Their robots.txt files allow ad pages, but PakWheels' Terms "
          "of Service forbid automated access, and OLX answered our scraper with HTTP 401 (not authorised). We also "
          "checked other sites:")
headers, rows = markdown_table(sources_md, "We also rejected these sites")
table(headers, rows, [6, 10.5])
doc.add_heading("robots.txt result", 2)
headers, rows = markdown_table(sources_md, "## robots.txt result")
table(headers, rows, [4, 9, 3.5])
doc.add_heading("Terms of Service review", 2)
headers, rows = markdown_table(sources_md, "## Terms of Service review")
table(headers, rows, [2.2, 4.1, 5.2, 3, 2])
doc.add_heading("Our rules", 2)
bullets([
    "One request at a time for each site, with a random wait of 3 to 6 seconds (9 to 12 seconds for CarSwitch).",
    "The scraper stops if a site refuses (HTTP 202, 401, 403 or 429). CarSwitch did this, so we stopped there and "
    "did not try to get around it.",
    "We do not collect names, phone numbers, emails, CNIC numbers, exact addresses or seller profile links.",
])

# --- 5. Method ---------------------------------------------------------------
doc.add_heading("5. Scraping Method", 1)
paragraph("**Both scrapers** use the same download function. For every page it checks robots.txt, uses the saved copy "
          "if there is one, waits, downloads the page, and writes the link, status and time to scrape_log.csv. An "
          "interrupted run can continue with --resume.")
doc.add_heading("Motors.pk", 2)
for step in ("Open the address behind the site's “Next” button to get a list of ads.",
             "Repeat until there are no older ads.",
             "Open each ad page and read the “Details” box (price, model, year, mileage, city and so on).",
             "Save one row for each ad in motorspk_raw.csv."):
    doc.add_paragraph(step, style="List Number")
doc.add_heading("CarSwitch", 2)
for step in ("Read the sitemap listed in robots.txt and keep the English ad links.",
             "Open each ad page.",
             "Read the car's details from the schema.org data inside the page (data made for search engines).",
             "Save one row for each ad in carswitch_raw.csv."):
    doc.add_paragraph(step, style="List Number 2")

# --- 6. Features -------------------------------------------------------------
doc.add_heading("6. Features and Target", 1)
paragraph(f"The clean dataset has {clean.shape[1]} columns. The main prediction target is **price_pkr**. The columns "
          "price_local and price_lakh are the same price in another form, so they must not be used as inputs to a "
          "model.")
headers, rows = markdown_table(ROOT / "docs" / "data_dictionary.md", "# Data dictionary")
table(headers, rows, [3.7, 2.3, 7.2, 3.3])

# --- 7. Raw data -------------------------------------------------------------
doc.add_heading("7. Raw Dataset Summary", 1)
names = {"motorspk": "Motors.pk (Pakistan)", "carswitch": "CarSwitch (UAE)"}
counts = raw["source"].value_counts()
table(["Source", "Raw ads"],
      [[names[s], f"{counts.get(s, 0):,}"] for s in names] + [["Total", f"{len(raw):,}"]], [8, 4])
paragraph("Missing values for each column (columns with no missing values are not shown):")
missing = raw.drop(columns="source").isna().groupby(raw["source"]).mean().T * 100
missing = missing[missing.max(axis=1) > 0].reindex(columns=list(names))
table(["Column", "Motors.pk missing", "CarSwitch missing"],
      [[column] + [f"{value:.0f}%" for value in row] for column, row in zip(missing.index, missing.values)], [6, 5, 5])

# --- 8. Cleaning -------------------------------------------------------------
doc.add_heading("8. Data Cleaning Decisions", 1)
bullets([
    "**Price:** text was changed to a number. UAE prices were converted to rupees at one fixed rate "
    "(1 AED = 75.2466 PKR, 18 December 2026, Rates By Exchange Rate API).",
    "**Mileage:** Motors.pk shows a range, so we used the middle and marked the row as an estimate.",
    "**Names:** different spellings of makes, cities and colours were changed to one spelling.",
    "**Missing text** became “Unknown”. Missing engine size was filled only from the same make and model in the same "
    "country.",
])
paragraph("The decision log shows every step that could remove ads:")
table(["Step", "Before", "After", "Removed", "Reason"], decisions.values.tolist(), [5, 1.7, 1.7, 2, 6.1])

# --- 9. EDA ------------------------------------------------------------------
doc.add_heading("9. EDA Findings", 1)
figure("01_price_distribution", "Most cars are in the lower price range and a few are very expensive. The log scale "
       "gives a more balanced shape.")
figure("02_top_makes", "The most common makes are different in the two countries.")
figure("03_price_vs_age", "Price against car age. The black line is the median price for each age.")
figure("04_price_vs_mileage", "Price against mileage. Motors.pk gives mileage ranges, so its dots form lines.")
figure("08_correlation", "Spearman correlation between price, age, mileage and engine size.")
doc.add_heading("Key findings", 2)
bullets(findings)
paragraph("These are asking prices, not final sale prices. The EDA notebook has more charts, including two interactive "
          "Plotly charts.")

# --- 10. Outliers ------------------------------------------------------------
doc.add_heading("10. Outlier Treatment", 1)
paragraph("We used the IQR rule for each country separately. A value is flagged if it is below Q1 - 1.5 x IQR or above "
          "Q3 + 1.5 x IQR.")
labels = {"price_lakh": "Price (lakh PKR)", "mileage_km": "Mileage (km)"}
table(["Column", "Country", "Lower fence", "Upper fence", "Flagged", "Flagged %"],
      [[labels[r["Column"]], r["Country"], f"{r['Lower fence']:,.1f}", f"{r['Upper fence']:,.1f}", r["Flagged"],
        f"{r['Flagged %']:.1f}%"] for _, r in iqr.iterrows()], [4, 2.6, 3, 3, 1.9, 2])
figure("09_outliers", "Box plots of price and mileage. Dots outside the whiskers are flagged.")
paragraph("**Decision: we keep the flagged cars.** High prices are normal for luxury makes and nearly new cars, and "
          "removing them would hide a real part of the market. Impossible values were already removed during "
          "cleaning. To limit the effect of expensive cars we report medians and use a log scale.")

# --- 11. Next steps ----------------------------------------------------------
doc.add_heading("11. Next Steps", 1)
if len(clean) < TARGET_ROWS:
    paragraph(f"**First:** reach {TARGET_ROWS:,} clean ads, by getting written permission from a large site or by "
              "adding another source that allows collection.")
bullets(["**Deliverable 2:** choose features, train and compare at least three price models, and tune the best one.",
         "**Deliverable 3:** build the FastAPI backend and the React frontend, and put the system online."])

output = ROOT / "docs" / "Used_Car_Price_Intelligence_Deliverable1.docx"
doc.save(output)
print("Saved", output.name, "with", figure_number, "figures")

#!/usr/bin/env python3
"""
================================================================================
CSE 413: Simulation and Modeling - Final Project
Presentation and Viva Defense Scripts (Full Academic English Version)
Generator Script for DOCX Deliverable
Strictly adhering to OS Lab Academic Document, IEEE, and Typography Standards.
================================================================================
"""

import os
import sys
from pathlib import Path

import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

# Setup paths based on script location
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
DOCS_DIR = PROJECT_ROOT / "docs"
DOCS_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DOCX = DOCS_DIR / "CSE413_Presentation_and_Viva_Scripts_English.docx"

# Color Palette Constants (Soft ash / gray fills, pure black text)
COLOR_HEADER_FILL = "F1F5F9"   # Soft ash / light gray
COLOR_ROW_ALT = "F8FAFC"       # Very light subtle gray
COLOR_WHITE = "FFFFFF"
COLOR_BLACK = "000000"         # Pure black
COLOR_BORDER = "CBD5E1"        # Clean light slate border
COLOR_CALLOUT_BORDER = "0F172A" # Dark slate border for callouts


def set_cell_background(cell, color_hex):
    """Set background shading for a table cell."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color_hex)
    tcPr.append(shd)


def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    """Set inner padding for a table cell in dxa (1 pt = 20 dxa)."""
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("w:top", top), ("w:bottom", bottom), ("w:left", left), ("w:right", right)]:
        node = OxmlElement(m)
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color=COLOR_BORDER, sz="4", val="single"):
    """Set subtle, clean borders on a table."""
    tblPr = table._tbl.tblPr
    tblBorders = OxmlElement("w:tblBorders")
    for border_name in ["top", "left", "bottom", "right", "insideH", "insideV"]:
        border = OxmlElement(f"w:{border_name}")
        border.set(qn("w:val"), val)
        border.set(qn("w:sz"), sz)
        border.set(qn("w:space"), "0")
        border.set(qn("w:color"), color)
        tblBorders.append(border)
    tblPr.append(tblBorders)


def add_callout(doc, text_list, title="", is_viva=False):
    """
    Create a professional academic callout box with a clean left border.
    Header fill is light ash/white, text is pure black, strictly avoiding long hyphens.
    """
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    
    cell = table.cell(0, 0)
    cell.width = Inches(6.5)
    
    bg_color = "F1F5F9" if is_viva else "F8FAFC"
    set_cell_background(cell, bg_color)
    set_cell_margins(cell, top=120, bottom=120, left=180, right=140)

    tcPr = cell._tc.get_or_add_tcPr()
    tcBorders = OxmlElement("w:tcBorders")
    
    left = OxmlElement("w:left")
    left.set(qn("w:val"), "single")
    left.set(qn("w:sz"), "24")  # 3pt
    left.set(qn("w:color"), COLOR_CALLOUT_BORDER)
    tcBorders.append(left)

    for b in ["top", "bottom", "right"]:
        node = OxmlElement(f"w:{b}")
        node.set(qn("w:val"), "none")
        tcBorders.append(node)
    tcPr.append(tcBorders)

    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    
    if title:
        run_title = p.add_run(f"{title}\n")
        run_title.font.name = "Times New Roman"
        run_title.font.size = Pt(11)
        run_title.font.bold = True
        run_title.font.color.rgb = RGBColor(0, 0, 0)

    for idx, line in enumerate(text_list):
        if idx > 0 or title:
            p_line = cell.add_paragraph()
        else:
            p_line = p
        p_line.paragraph_format.space_before = Pt(2)
        p_line.paragraph_format.space_after = Pt(2)
        p_line.paragraph_format.line_spacing = 1.15
        p_line.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        
        run = p_line.add_run(line)
        run.font.name = "Times New Roman"
        run.font.size = Pt(11)
        run.font.color.rgb = RGBColor(0, 0, 0)

    # Empty spacer paragraph after table
    p_after = doc.add_paragraph()
    p_after.paragraph_format.space_before = Pt(0)
    p_after.paragraph_format.space_after = Pt(4)


def add_custom_heading(doc, text, level):
    """Add a heading styled strictly with Times New Roman and pure black."""
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name = "Times New Roman"
    run.font.bold = True
    run.font.color.rgb = RGBColor(0, 0, 0)
    
    if level == 1:
        run.font.size = Pt(16)
        p.paragraph_format.space_before = Pt(14)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.keep_with_next = True
    elif level == 2:
        run.font.size = Pt(13)
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.keep_with_next = True
    elif level == 3:
        run.font.size = Pt(11.5)
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = True
    return p


def add_body_paragraph(doc, text, bold_prefix=""):
    """Add a fully justified body paragraph with 12pt Times New Roman text."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.15
    
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        r_pre.font.name = "Times New Roman"
        r_pre.font.size = Pt(12)
        r_pre.font.bold = True
        r_pre.font.color.rgb = RGBColor(0, 0, 0)
        
    r_body = p.add_run(text)
    r_body.font.name = "Times New Roman"
    r_body.font.size = Pt(12)
    r_body.font.color.rgb = RGBColor(0, 0, 0)
    return p


def build_table(doc, headers, rows_data):
    """
    Build a table compliant with OS Lab styling:
    - Headers in soft ash / light gray (#F1F5F9), NEVER black/charcoal
    - Bold pure black text
    - Thin subtle borders
    - Alternating row background
    """
    table = doc.add_table(rows=len(rows_data) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)
    
    # Header row
    hdr_cells = table.rows[0].cells
    for i, header_text in enumerate(headers):
        hdr_cells[i].text = header_text
        set_cell_background(hdr_cells[i], COLOR_HEADER_FILL)
        set_cell_margins(hdr_cells[i], top=120, bottom=120, left=140, right=140)
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for r in p.runs:
            r.font.name = "Times New Roman"
            r.font.size = Pt(10.5)
            r.font.bold = True
            r.font.color.rgb = RGBColor(0, 0, 0)

    # Data rows
    for r_idx, row_data in enumerate(rows_data):
        row_cells = table.rows[r_idx + 1].cells
        row_bg = COLOR_ROW_ALT if (r_idx % 2 == 1) else COLOR_WHITE
        for c_idx, cell_value in enumerate(row_data):
            row_cells[c_idx].text = str(cell_value)
            set_cell_background(row_cells[c_idx], row_bg)
            set_cell_margins(row_cells[c_idx], top=80, bottom=80, left=120, right=120)
            p = row_cells[c_idx].paragraphs[0]
            if c_idx == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for r in p.runs:
                r.font.name = "Times New Roman"
                r.font.size = Pt(10)
                r.font.color.rgb = RGBColor(0, 0, 0)

    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(2)
    p_sp.paragraph_format.space_after = Pt(4)


def build_document():
    doc = docx.Document()
    
    # Page Setup: Standard Letter / A4, 1-inch margins
    sections = doc.sections
    for s in sections:
        s.top_margin = Inches(1.0)
        s.bottom_margin = Inches(1.0)
        s.left_margin = Inches(1.0)
        s.right_margin = Inches(1.0)

    # =========================================================================
    # DOCUMENT COVER / TITLE
    # =========================================================================
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(12)
    p_title.paragraph_format.space_after = Pt(4)
    r1 = p_title.add_run("CSE 413: Simulation and Modeling | Final Project Defense Guide\n")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(16)
    r1.font.bold = True
    r1.font.color.rgb = RGBColor(0, 0, 0)

    r2 = p_title.add_run("Simulation and Modeling of Ramadan Price Surges in Bangladesh Staples\n")
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(13)
    r2.font.bold = True
    r2.font.color.rgb = RGBColor(0, 0, 0)

    r3 = p_title.add_run("Comprehensive Presentation Scripts & Viva Voce Defense Guide (Part-by-Part in Academic English)\n")
    r3.font.name = "Times New Roman"
    r3.font.size = Pt(11)
    r3.font.italic = True
    r3.font.color.rgb = RGBColor(0, 0, 0)

    # Metadata Table
    meta_headers = ["Project Dimension", "Academic Specification"]
    meta_rows = [
        ["Course Title", "Simulation and Modeling (CSE 413)"],
        ["Academic Level / Term", "Level 4, Term 1 (4/1) | Credit Hour: 3.0"],
        ["Course Instructor", "Audity Ghosh, Lecturer, Department of CSE, UITS"],
        ["Student Name & ID", "Kazi Md. Azhar Uddin Abeer (4xrhd) | Dept. of CSE, UITS"],
        ["Primary Dataset", "United Nations World Food Programme (WFP) Market Prices (2006 to 2026)"],
        ["Target Commodities", "Coarse Rice, Masur Lentils, Palm Oil, Wheat Flour (Atta)"],
        ["Market Jurisdictions", "Dhaka Division (Urban Consumer) & National Average (Producer Weighted)"],
        ["Methodological Framework", "NumPy Vectors, Matrix Algebra, t-Tests, Chi-Square GOF, Monte Carlo, 3D Phase Animation"]
    ]
    build_table(doc, meta_headers, meta_rows)

    # =========================================================================
    # SECTION 1: PRESENTATION OPENING & PROJECT OVERVIEW
    # =========================================================================
    add_custom_heading(doc, "Section 1: Presentation Opening & Project Overview", level=1)
    
    add_body_paragraph(doc, 
        "The presentation opening establishes the research motivation, outlines the long-term empirical dataset, and formulates the primary hypothesis separating media sensationalism from statistical reality.",
        bold_prefix="Presentation Strategy: "
    )

    add_callout(doc, [
        "Slide Title: Simulation and Modeling of Ramadan Food Price Surges in Bangladesh (2006 to 2026)",
        "1. Context & Motivation: Annual media debates and public anxiety surrounding alleged sharp retail price spikes of essential food staples preceding the Islamic holy month of Ramadan.",
        "2. Core Research Question: Are Ramadan price surges statistically significant, or do they represent standard seasonal variance and macro-economic drift?",
        "3. Empirical Foundation: United Nations World Food Programme (WFP) monthly retail and wholesale price database spanning 20 years (2006 to 2026, 204 monthly records).",
        "4. Four Target Essential Staples: Coarse Rice (National caloric anchor), Masur Lentils (Primary protein), Palm Oil (Cooking medium), and Wheat Flour / Atta (Secondary staple).",
        "5. Dual Market Series: Dhaka Division (Import-dependent mega-consumer hub) and National Average (Production-weighted baseline)."
    ], title="Slide 1 Outline: Key Presentation Bullet Points", is_viva=False)

    add_callout(doc, [
        "\"Good morning, respected teacher and dear fellow classmates. Welcome to our CSE 413 Final Project presentation on 'Simulation and Modeling of Ramadan Price Surges in Bangladesh Staples'.\"",
        "",
        "\"Every year in Bangladesh, the onset of Ramadan triggers widespread public debates and headlines alleging systemic, opportunistic price gouging across retail food markets. The primary goal of our project was to replace anecdotal assumptions with rigorous scientific modeling using the principles of Simulation and Modeling, verifying whether these price shocks are genuinely statistically significant.\"",
        "",
        "\"To accomplish this, we curated 20 years of empirical market records from the United Nations World Food Programme, covering 2006 through 2026. Because the Islamic Hijri calendar is lunar, Ramadan shifts forward by roughly 11 days each Gregorian year. We engineered an astronomical calendar-drift algorithm to identify the exact 'Flag Month' containing Ramadan and contrasted it against a 2-month pre-Ramadan baseline to compute normalized price surges across four core commodities: Coarse Rice, Masur Lentils, Palm Oil, and Wheat Flour.\"",
        "",
        "\"Our complete investigation strictly follows the course lab curriculum across 8 modules: vector and scalar mathematical analysis, 4x4 linear algebra matrix operations, probability distributions, one-sample and two-sample hypothesis testing, Chi-Square goodness-of-fit testing, Monte Carlo risk simulation, and dynamic 3D phase-space trajectory animation.\""
    ], title="Verbatim Speaking Script: Presentation Opening", is_viva=False)

    add_custom_heading(doc, "Expected Viva Voce Questions & Answers: Project Overview & Dataset", level=2)

    add_callout(doc, [
        "Question 1: What motivated you to choose Ramadan price surges for a Simulation and Modeling project?",
        "Answer: Food price stability is directly linked to household welfare and food security in developing economies like Bangladesh. While public discourse often presumes rampant price gouging, policy-makers need quantitative, empirical evidence to determine whether market interventions like open market sales or import tariff cuts are genuinely warranted. Applying formal modeling techniques like hypothesis testing, goodness-of-fit distributions, and Monte Carlo risk assessment allows us to rigorously evaluate the empirical reality.",
        "",
        "Question 2: How did you define and compute the Ramadan Price Surge mathematically?",
        "Answer: The price surge is defined as the proportional change of the Ramadan flag-month price relative to the 2-month pre-Ramadan baseline average:",
        "Surge = [ P(flag_month) / mean(P(baseline_m1), P(baseline_m2)) ] - 1",
        "Here, P(flag_month) represents the retail price during the calendar month containing the plurality of Ramadan fasting days, while baseline_m1 and baseline_m2 represent the two calendar months immediately prior to Ramadan onset.",
        "",
        "Question 3: Why did you examine both Dhaka Division and National market series separately?",
        "Answer: Dhaka represents an urban mega-consumer center with zero agricultural production, making it highly vulnerable to wholesale supply bottlenecks and retail distribution markups. Conversely, the National series aggregates production districts and secondary wholesale markets across all divisions. Analyzing both series reveals whether price volatility is localized to metropolitan supply chains or structural across the national economy."
    ], title="Viva Defense: Project Overview & Methodology", is_viva=True)

    # =========================================================================
    # SECTION 2: PART 1 - SCALAR AND VECTOR MATHEMATICAL ANALYSIS
    # =========================================================================
    add_custom_heading(doc, "Section 2: Part 1 - Scalar and Vector Mathematical Analysis", level=1)
    
    add_body_paragraph(doc, 
        "Adhering strictly to Lab Day 1, Part 1 applies NumPy vector operations and scalar mathematical functions to the 20-year national Coarse Rice Ramadan surge series.",
        bold_prefix="Module Summary: "
    )

    add_callout(doc, [
        "Slide Title: Part 1 - Vector & Scalar Mathematical Operations (Lab Day 1)",
        "1. Objective: Implement fundamental vector analytics on the 20-year national Coarse Rice surge vector.",
        "2. Key Descriptive Vector Metrics:",
        "   - Vector Length (len): 20 observations (2006 to 2026).",
        "   - Maximum Surge (np.max): +11.68% observed in 2009 (Index 3 via np.argmax).",
        "   - Minimum Surge (np.min): -6.10% observed in 2008 (Index 2 via np.argmin).",
        "   - Arithmetic Mean (np.mean): +1.07% | Median (np.median): +0.00%.",
        "   - Sample Standard Deviation (np.std with ddof=1): 7.12%.",
        "   - Cumulative Vector Sum (np.sum): 0.2138.",
        "3. Scalar & Element-wise Mathematical Functions: np.sin, np.cos, np.tan, np.exp, np.abs, np.sqrt, np.round, np.floor, np.ceil, np.log."
    ], title="Slide 2 Outline: Key Presentation Bullet Points", is_viva=False)

    add_callout(doc, [
        "\"Moving to Part 1 of our presentation, we executed vector and scalar mathematical operations following the exact syllabus of Lab Day 1.\"",
        "",
        "\"Focusing on the 20-year Ramadan price surge series for Coarse Rice at the national level, we applied NumPy's core vector functions. The vector comprises 20 observations. We identified that the maximum surge reached +11.68% in 2009, located at index 3 using np.argmax. Conversely, the minimum surge dropped to -6.10% in 2008 at index 2, reflecting post-crisis market adjustments.\"",
        "",
        "\"The arithmetic mean surge across the two decades is modest at +1.07%, while the median is virtually 0.00%. However, the sample standard deviation stands at 7.12%, which is nearly seven times larger than the mean. This demonstrates that while the average price rise is mild, individual years experience substantial market volatility.\"",
        "",
        "\"We also demonstrated element-wise mathematical transformations, including trigonometric functions, exponential modeling, rounding functions, and logarithmic conversions, verifying the algebraic integrity of our price series.\""
    ], title="Verbatim Speaking Script: Part 1 Vector Analysis", is_viva=False)

    add_custom_heading(doc, "Expected Viva Voce Questions & Answers: Part 1 Vector Operations", level=2)

    add_callout(doc, [
        "Question 1: Why did you specify ddof=1 when calculating the sample standard deviation in NumPy?",
        "Answer: By default, NumPy's np.std() computes the population standard deviation using N in the denominator (ddof=0). However, because our 20 years of WFP market data represent an empirical sample rather than the infinite population of all possible market states, one degree of freedom is consumed estimating the sample mean. According to Bessel's correction, dividing by N - 1 provides an unbiased estimator of population variance. Setting ddof=1 (Delta Degrees of Freedom = 1) guarantees this statistical correctness.",
        "",
        "Question 2: What is the practical distinction between np.max() and np.argmax()?",
        "Answer: np.max() returns the maximum scalar value present in the array (such as 0.1168 or 11.68% for rice), whereas np.argmax() returns the integer positional index where that maximum value first occurs (index 3, corresponding to the year 2009).",
        "",
        "Question 3: Why is np.log() utilized in financial time series rather than raw price changes?",
        "Answer: Logarithmic returns possess continuous compounding properties, are time-additive across successive periods, and exhibit greater statistical symmetry. This prevents the upward skew inherent in percentage calculations and stabilizes variance across multi-decade price series."
    ], title="Viva Defense: Part 1 Vector Analysis", is_viva=True)

    # =========================================================================
    # SECTION 3: PART 2 - MULTI-COMMODITY MATRIX OPERATIONS & LINEAR ALGEBRA
    # =========================================================================
    add_custom_heading(doc, "Section 3: Part 2 - Multi-Commodity Matrix Operations & Linear Algebra", level=1)
    
    add_body_paragraph(doc, 
        "Following Lab Day 2, Part 2 constructs 4x4 price return correlation matrices A (Dhaka) and B (National) across all four commodities, evaluating determinant, rank, inverse, eigenvalues, and matrix arithmetic.",
        bold_prefix="Module Summary: "
    )

    add_callout(doc, [
        "Slide Title: Part 2 - Matrix Operations & Linear Algebra (Lab Day 2)",
        "1. Objective: Model multi-commodity co-movements using 4x4 price return correlation matrices.",
        "2. Matrix Structure: Matrix A (Dhaka Consumer Market) and Matrix B (National Benchmark), dimensions 4x4.",
        "3. Linear Algebra Properties:",
        "   - Determinants: det(A) = 0.7655 > 0, det(B) = 0.7535 > 0 (Non-singular systems).",
        "   - Matrix Rank: Full rank (Rank = 4), confirming absence of collinearity.",
        "   - Matrix Invertibility: Non-zero determinants guarantee the existence of unique inverse matrices A^-1 and B^-1.",
        "   - Characteristic Polynomial & Eigenvalues: Solved via np.poly() and np.linalg.eig(). All eigenvalues are strictly positive, confirming positive definiteness.",
        "4. Matrix Arithmetic: Addition (A + B), Subtraction (A - B), and Matrix Multiplication (A · B).",
        "5. Visualizations: Flattened sequence line plot, correlation scatter plot, Seaborn annotated heatmap, and 3-panel arithmetic subplots."
    ], title="Slide 3 Outline: Key Presentation Bullet Points", is_viva=False)

    add_callout(doc, [
        "\"In Part 2, we advanced into multi-commodity linear algebra and matrix operations as prescribed in Lab Day 2.\"",
        "",
        "\"We structured the monthly percentage returns of the four commodities into two 4x4 correlation matrices: Matrix A for Dhaka Division and Matrix B for the National series. Evaluating their algebraic properties revealed that det(A) = 0.7655 and det(B) = 0.7535. Both matrices possess full rank equal to 4.\"",
        "",
        "\"Because the determinants are strictly positive, both matrices are non-singular and uniquely invertible. Using np.poly and np.linalg.eig, we determined their characteristic polynomials and eigenvalues. All eigenvalues are strictly positive, proving that the market system is positive-definite and devoid of degenerate collinearity.\"",
        "",
        "\"Finally, we conducted matrix addition, subtraction, and multiplication, visualizing the cross-commodity relationships through flattened line graphs, correlation scatter plots, Seaborn heatmaps, and 3-panel subplots.\""
    ], title="Verbatim Speaking Script: Part 2 Matrix Algebra", is_viva=False)

    add_custom_heading(doc, "Expected Viva Voce Questions & Answers: Part 2 Matrix Algebra", level=2)

    add_callout(doc, [
        "Question 1: What does a non-zero determinant (det = 0.7655) signify in a commodity correlation matrix?",
        "Answer: If the determinant were zero, the matrix would be singular, indicating that one commodity's price movements could be expressed as an exact linear combination of the others (perfect multicollinearity). A determinant of 0.7655 and full rank of 4 confirms that all four food staples exhibit distinct, linearly independent price trajectories without mathematical redundancy.",
        "",
        "Question 2: How do you solve for the characteristic polynomial and eigenvalues?",
        "Answer: The characteristic equation is defined as det(A - lambda * I) = 0, where A is the correlation matrix, lambda represents the eigenvalues, and I is the 4x4 identity matrix. In Python, we utilized np.poly(A) to derive the coefficients of the 4th-degree polynomial and np.linalg.eig(A) to solve for the four corresponding eigenvalues and eigenvectors.",
        "",
        "Question 3: What economic insight is revealed by the difference matrix (A - B)?",
        "Answer: The difference matrix (A - B) highlights that urban retail markets in Dhaka exhibit higher cross-commodity co-movements than national averages, particularly between edible oil and rice. This reflects synchronized distributor pricing and immediate retail pass-through in metropolitan wholesale hubs."
    ], title="Viva Defense: Part 2 Matrix Algebra", is_viva=True)

    # =========================================================================
    # SECTION 4: PART 3 - PROBABILITY DISTRIBUTIONS & RANDOM NUMBERS
    # =========================================================================
    add_custom_heading(doc, "Section 4: Part 3 - Probability Distributions & Random Variate Generation", level=1)
    
    add_body_paragraph(doc, 
        "Following Lab Day 3, Part 3 models theoretical probability distributions, demonstrates continuous random sampling, and establishes experimental reproducibility via fixed pseudorandom seeds.",
        bold_prefix="Module Summary: "
    )

    add_callout(doc, [
        "Slide Title: Part 3 - Probability Distributions & Random Variates (Lab Day 3)",
        "1. Objective: Simulate continuous stochastic processes using standard probability distributions.",
        "2. Uniform Distribution: Models equiprobable random states across a bounded interval [a, b], with flat density f(x) = 1 / (b - a).",
        "3. Normal / Gaussian Distribution: Bell-shaped curve governed by mean mu and standard deviation sigma, modeling realistic economic clustering around central tendencies.",
        "4. Seed Demonstration & Reproducibility: Utilization of np.random.seed(42) to lock the internal state of the pseudorandom generator, ensuring that simulation runs generate identical numerical sequences across diverse computing environments."
    ], title="Slide 4 Outline: Key Presentation Bullet Points", is_viva=False)

    add_callout(doc, [
        "\"Part 3 focuses on the stochastic foundation of our simulation architecture, following Lab Day 3.\"",
        "",
        "\"We implemented both Uniform and Normal probability models using SciPy and NumPy. While uniform distributions represent states where all outcomes have equal likelihood, real-world price shocks naturally cluster around a central mean with diminishing probabilities for extreme tail events, conforming to Gaussian distributions.\"",
        "",
        "\"Crucially, we demonstrated the role of pseudorandom seed initialization using np.random.seed(42). In computational science, computers produce pseudorandom numbers via deterministic mathematical sequences. Setting a fixed seed guarantees identical execution states, ensuring that our experimental simulations can be audited and reproduced by any peer reviewer or examiner.\""
    ], title="Verbatim Speaking Script: Part 3 Probability Distributions", is_viva=False)

    add_custom_heading(doc, "Expected Viva Voce Questions & Answers: Part 3 Probability Distributions", level=2)

    add_callout(doc, [
        "Question 1: Why is seed initialization essential in computational simulation?",
        "Answer: Pseudorandom number generators rely on mathematical recurrence algorithms initialized by an internal seed. Without setting a seed, the generator pulls from hardware entropy (such as system time), yielding different numbers on every execution. Fixing the seed guarantees deterministic reproducibility, which is an indispensable requirement for scientific research and verification.",
        "",
        "Question 2: What is the mathematical relationship between the Probability Density Function (PDF) and Cumulative Distribution Function (CDF)?",
        "Answer: The PDF f(x) represents the relative likelihood of a continuous random variable taking on a value near x. The CDF F(x) represents the cumulative integral of the PDF from negative infinity up to x, measuring the probability that the random variable is less than or equal to x: F(x) = P(X <= x) = Integral[ -inf to x ] f(u) du."
    ], title="Viva Defense: Part 3 Probability Distributions", is_viva=True)

    # =========================================================================
    # SECTION 5: PART 4 - HYPOTHESIS TESTING: ONE-SAMPLE T-TEST
    # =========================================================================
    add_custom_heading(doc, "Section 5: Part 4 - Hypothesis Testing: One-Sample t-Test", level=1)
    
    add_body_paragraph(doc, 
        "Following Lab Day 6, Part 4 implements a structured 6-step hypothesis test evaluating whether national Ramadan price surges are significantly greater than zero.",
        bold_prefix="Module Summary: "
    )

    add_callout(doc, [
        "Slide Title: Part 4 - Hypothesis Testing: One-Sample t-Test (Lab Day 6)",
        "1. Research Question: Is the average Ramadan price surge across commodities significantly different from zero (H0: mu = 0)?",
        "2. The 6-Step Research Methodology:",
        "   - Step 1 (Dataset): Sample of 80 pooled national commodity surge records.",
        "   - Step 2 (Hypothesized Population Mean): Null benchmark mu_0 = 0.00.",
        "   - Step 3 (Test Execution): Applied scipy.stats.ttest_1samp(data, 0.0).",
        "   - Step 4 (Numerical Results): Sample Mean = +0.51%, t-Statistic = 0.82, df = 79, p-Value = 0.4133.",
        "   - Step 5 (Decision at alpha = 0.05): Fail to reject H0 since p-value (0.4133) > 0.05.",
        "   - Step 6 (Visualization): Error-bar chart contrasting sample mean against the zero benchmark."
    ], title="Slide 5 Outline: Key Presentation Bullet Points", is_viva=False)

    add_callout(doc, [
        "\"In Part 4, we conducted our primary inferential statistical test: the One-Sample t-Test, strictly adhering to the 6-step testing protocol from Lab Day 6.\"",
        "",
        "\"We tested the null hypothesis H0: mu = 0, which posits that the true average Ramadan price surge is zero, against the alternative hypothesis H1: mu != 0. Utilizing our pooled sample of 80 national commodity observations, the sample mean surge stood at +0.51%.\"",
        "",
        "\"The test produced a t-statistic of 0.82 across 79 degrees of freedom, yielding a p-value of 0.4133. Because 0.4133 is substantially higher than our 5% significance threshold (alpha = 0.05), we fail to reject the null hypothesis.\"",
        "",
        "\"The economic interpretation is profound: across the aggregate food basket, Ramadan price increases are not statistically significant over a 20-year horizon. While specific items like lentils rise, offsetting declines in commodities like palm oil mean there is no systemic, basket-wide price inflation.\""
    ], title="Verbatim Speaking Script: Part 4 One-Sample t-Test", is_viva=False)

    add_custom_heading(doc, "Expected Viva Voce Questions & Answers: Part 4 One-Sample t-Test", level=2)

    add_callout(doc, [
        "Question 1: Since your p-value is 0.4133 and you failed to reject H0, does this mean commodity prices never rise during Ramadan?",
        "Answer: No, that is an incorrect interpretation. Failing to reject the null hypothesis indicates that across all four commodities combined, the aggregate mean surge (+0.51%) cannot be distinguished from standard market noise at the 5% significance level. However, disaggregated analysis shows commodity heterogeneity: Masur Lentils experience consistent positive surges (+1.94%) and Rice averages +1.07%, but Palm Oil drops (-0.70%) due to seasonal trade dynamics. The aggregate null result proves that Ramadan does not cause uniform, systemic hyperinflation across all staple markets.",
        "",
        "Question 2: What is the formula for the one-sample t-statistic?",
        "Answer: The one-sample t-statistic is computed as:",
        "t = (x_bar - mu_0) / (s / sqrt(n))",
        "where x_bar is the sample mean, mu_0 is the hypothesized population mean (0.0), s is the sample standard deviation, and n is the sample size.",
        "",
        "Question 3: Define Type I Error and its connection to alpha = 0.05.",
        "Answer: A Type I error occurs when a true null hypothesis is incorrectly rejected (a false positive). Setting the significance level alpha at 0.05 caps the maximum acceptable probability of committing a Type I error at exactly 5%."
    ], title="Viva Defense: Part 4 One-Sample t-Test", is_viva=True)

    # =========================================================================
    # SECTION 6: PART 5 - HYPOTHESIS TESTING: TWO-SAMPLE T-TEST
    # =========================================================================
    add_custom_heading(doc, "Section 6: Part 5 - Hypothesis Testing: Two-Sample t-Test", level=1)
    
    add_body_paragraph(doc, 
        "Following Lab Day 6, Part 5 applies an independent two-sample t-test with pooled variance to evaluate whether monthly price returns during Ramadan flag months differ from ordinary non-Ramadan months.",
        bold_prefix="Module Summary: "
    )

    add_callout(doc, [
        "Slide Title: Part 5 - Two-Sample t-Test with Pooled Variance (Lab Day 6)",
        "1. Objective: Contrast monthly price returns during Ramadan flag months against non-Ramadan months.",
        "2. Independent Datasets:",
        "   - Sample 1 (Ramadan Months): n1 = 84 observations.",
        "   - Sample 2 (Non-Ramadan Months): n2 = 868 observations.",
        "3. Mathematical Formulations:",
        "   - Pooled Variance: sp^2 = [ (n1 - 1)s1^2 + (n2 - 1)s2^2 ] / [ n1 + n2 - 2 ]",
        "   - Standard Error: SE = sqrt( sp^2 * (1/n1 + 1/n2) )",
        "   - Degrees of Freedom: df = n1 + n2 - 2 = 84 + 868 - 2 = 950.",
        "4. Numerical Results: t-Statistic = -1.71, p-Value = 0.0876 > 0.05.",
        "5. 95% Confidence Interval: [-0.0163, +0.0011]. Inclusion of zero confirms non-significance."
    ], title="Slide 6 Outline: Key Presentation Bullet Points", is_viva=False)

    add_callout(doc, [
        "\"In Part 5, we conducted an independent Two-Sample t-Test with pooled variance to compare market returns between Ramadan and non-Ramadan periods.\"",
        "",
        "\"Sample 1 comprises 84 Ramadan flag-month observations, while Sample 2 contains 868 non-Ramadan monthly observations. Under the assumption of equal variances, we computed the pooled variance sp^2, yielding 950 degrees of freedom.\"",
        "",
        "\"The test resulted in a t-statistic of -1.71 and a p-value of 0.0876. Furthermore, the 95% confidence interval for the difference between the two sample means spans from -1.63% to +0.11%.\"",
        "",
        "\"Because the p-value exceeds 0.05 and the confidence interval encloses zero, we fail to reject the null hypothesis. This confirms that monthly staple food price returns during Ramadan do not systematically decouple from standard seasonal drift across a 20-year timeframe.\""
    ], title="Verbatim Speaking Script: Part 5 Two-Sample t-Test", is_viva=False)

    add_custom_heading(doc, "Expected Viva Voce Questions & Answers: Part 5 Two-Sample t-Test", level=2)

    add_callout(doc, [
        "Question 1: What is pooled variance and when is it required?",
        "Answer: Pooled variance (sp^2) is a weighted average of two sample variances, weighted by their respective degrees of freedom. It is utilized when conducting a two-sample t-test under the assumption that both independent populations share an equal underlying variance (homoscedasticity).",
        "",
        "Question 2: Why are the degrees of freedom calculated as n1 + n2 - 2 = 950?",
        "Answer: Two parameters (the means of Sample 1 and Sample 2) must be estimated from the empirical data to compute the sample variances. Each estimated parameter reduces the degrees of freedom by one. Thus, df = (n1 - 1) + (n2 - 1) = n1 + n2 - 2, giving 84 + 868 - 2 = 950.",
        "",
        "Question 3: How does the 95% confidence interval validate the hypothesis decision?",
        "Answer: The confidence interval [-0.0163, +0.0011] bounds the true population mean difference. Because zero is contained within this interval, a zero difference is plausible at the 95% confidence level, mathematically corroborating the decision to fail to reject H0."
    ], title="Viva Defense: Part 5 Two-Sample t-Test", is_viva=True)

    # =========================================================================
    # SECTION 7: PART 6 - CHI-SQUARE GOODNESS-OF-FIT TEST
    # =========================================================================
    add_custom_heading(doc, "Section 7: Part 6 - Chi-Square Goodness-of-Fit Test", level=1)
    
    add_body_paragraph(doc, 
        "Following Lab Day 6, Part 6 implements an 8-step Chi-Square goodness-of-fit framework to test whether commodity price surges conform to a theoretical Normal distribution versus a Uniform distribution.",
        bold_prefix="Module Summary: "
    )

    chi_headers = ["Commodity / Series", "Hypothesized Dist.", "N", "Bins (k)", "Chi2 Stat", "DF", "Critical (0.05)", "P-Value", "Statistical Decision"]
    chi_rows = [
        ["Rice (Coarse)", "Normal", "20", "4", "6.80", "3", "7.81", "0.0786", "Fail to reject H0 (Conforms)"],
        ["Lentils (Masur)", "Normal", "20", "4", "1.60", "3", "7.81", "0.6594", "Fail to reject H0 (Conforms)"],
        ["Palm Oil", "Normal", "20", "4", "5.20", "3", "7.81", "0.1577", "Fail to reject H0 (Conforms)"],
        ["Wheat Flour", "Normal", "20", "4", "5.20", "3", "7.81", "0.1577", "Fail to reject H0 (Conforms)"],
        ["Rice (Coarse)", "Uniform", "20", "4", "13.20", "3", "7.81", "0.0042", "Reject H0 (Rejected)"],
        ["Lentils (Masur)", "Uniform", "20", "4", "14.80", "3", "7.81", "0.0020", "Reject H0 (Rejected)"],
        ["Palm Oil", "Uniform", "20", "4", "28.40", "3", "7.81", "0.0000", "Reject H0 (Rejected)"],
        ["Wheat Flour", "Uniform", "20", "4", "16.80", "3", "7.81", "0.0008", "Reject H0 (Rejected)"]
    ]
    build_table(doc, chi_headers, chi_rows)

    add_callout(doc, [
        "\"Part 6 details our Chi-Square Goodness-of-Fit analysis following the 8-step protocol of Lab Day 6.\"",
        "",
        "\"We partitioned the 20-year empirical surge observations of each commodity into 4 equal-probability quartile bins, yielding an expected frequency Ei = 5 per bin and df = 4 - 1 = 3. At alpha = 0.05, the critical value is 7.81.\"",
        "",
        "\"Our empirical results confirm that the Normal distribution cannot be rejected for any of the four individual commodities. For instance, Masur Lentils yielded a Chi-Square statistic of only 1.60 with p = 0.6594, demonstrating an exceptional fit to Gaussian behavior.\"",
        "",
        "\"Conversely, testing against a Uniform distribution resulted in severe rejection across all staples, with Chi-Square statistics reaching up to 28.40 and p-values well below 0.005. This decisively establishes that food price surges cluster around stable central tendencies rather than spreading evenly across arbitrary ranges.\""
    ], title="Verbatim Speaking Script: Part 6 Chi-Square Test", is_viva=False)

    add_custom_heading(doc, "Expected Viva Voce Questions & Answers: Part 6 Chi-Square Test", level=2)

    add_callout(doc, [
        "Question 1: State the Chi-Square goodness-of-fit formula and explain its objective.",
        "Answer: The Chi-Square goodness-of-fit test statistic is:",
        "Chi2 = Sum[ (O_i - E_i)^2 / E_i ]",
        "where O_i represents the observed frequency in bin i and E_i represents the expected frequency under the hypothesized distribution. The test evaluates whether observed bin counts deviate from theoretical expectations by more than what could be expected from random chance.",
        "",
        "Question 2: Why was the Uniform distribution rejected while the Normal distribution was accepted?",
        "Answer: The Uniform distribution assumes equiprobable dispersion across all surge magnitudes. However, economic price changes are dominated by central clustering around average costs, with extreme price surges occurring rarely in the distribution tails. The Gaussian bell curve accommodates this central clustering, whereas the uniform model produces massive squared discrepancies (O_i - E_i)^2.",
        "",
        "Question 3: What is the rule of thumb regarding expected bin frequencies in Chi-Square testing?",
        "Answer: For Chi-Square approximations to remain mathematically valid, each bin should have an expected frequency E_i of at least 5. With 20 observations divided into 4 bins, our expected frequency was exactly 20 / 4 = 5, strictly satisfying this requirement."
    ], title="Viva Defense: Part 6 Chi-Square Test", is_viva=True)

    # =========================================================================
    # SECTION 8: PART 7 - MONTE CARLO SIMULATION & PRICE RISK ASSESSMENT
    # =========================================================================
    add_custom_heading(doc, "Section 8: Part 7 - Monte Carlo Simulation & Price Risk Assessment", level=1)
    
    add_body_paragraph(doc, 
        "Following Lab Day 4, Part 7 executes a Monte Carlo risk simulation evaluating the probability that future Coarse Rice Ramadan surges exceed a critical 10% policy threshold, analyzing convergence across sample sizes N up to 50,000.",
        bold_prefix="Module Summary: "
    )

    mc_headers = ["Sample Size (N)", "Simulated Risk P(>10%)", "Exact Analytical P", "Absolute Error", "Numerical Status"]
    mc_rows = [
        ["1,000", "10.20%", "10.49%", "0.00286", "Initial Exploration"],
        ["5,000", "10.74%", "10.49%", "0.00254", "Stabilizing"],
        ["10,000", "10.57%", "10.49%", "0.00084", "High Precision Match"],
        ["50,000", "10.76%", "10.49%", "0.00272", "Asymptotic Convergence"]
    ]
    build_table(doc, mc_headers, mc_rows)

    add_callout(doc, [
        "\"In Part 7, we implemented a Monte Carlo simulation engine tailored for food security risk management, adhering to Lab Day 4.\"",
        "",
        "\"Government planners are acutely concerned with tail risks: what is the probability that rice prices surge beyond a 10% critical threshold during the upcoming Ramadan? Using our empirical parameters (mean 1.07%, standard deviation 7.12%), the analytical Gaussian benchmark equals 10.49%.\"",
        "",
        "\"We executed Monte Carlo loops across 1,000 to 50,000 iterations. At 1,000 trials, the simulated probability was 10.20%. By 10,000 trials, the estimate converged to 10.57%, achieving an absolute error of only 0.0008. This verifies the Law of Large Numbers in action.\"",
        "",
        "\"From a policy perspective, a 10.5% probability indicates that an extreme price surge occurs roughly once every 10 Ramadans. Consequently, the Ministry of Food should maintain a 10% emergency open-market buffer stock ahead of Ramadan to guarantee price stability.\""
    ], title="Verbatim Speaking Script: Part 7 Monte Carlo Simulation", is_viva=False)

    add_custom_heading(doc, "Expected Viva Voce Questions & Answers: Part 7 Monte Carlo Simulation", level=2)

    add_callout(doc, [
        "Question 1: Explain the operational mechanics of a Monte Carlo simulation.",
        "Answer: Monte Carlo simulation is a computational algorithm that models stochastic uncertainty by drawing thousands of independent pseudorandom variates from parameterized probability distributions. Each draw represents a simulated scenario. The proportion of iterations satisfying a specific threshold condition serves as the numerical estimator of the event's probability.",
        "",
        "Question 2: What mathematical law ensures that Monte Carlo simulations converge?",
        "Answer: The Law of Large Numbers (LLN) guarantees that as the number of independent trials N approaches infinity, the sample average of simulated outcomes converges almost surely to the expected population value, causing the estimation error to decline at a rate proportional to 1 / sqrt(N).",
        "",
        "Question 3: How was the exact analytical probability of 10.49% calculated?",
        "Answer: We evaluated the standard normal Z-score:",
        "Z = (Threshold - mu) / sigma = (0.10 - 0.0107) / 0.0712 = 1.2542",
        "P(Surge > 0.10) = 1 - Phi(1.2542) = 1 - 0.8951 = 0.1049 (10.49%)."
    ], title="Viva Defense: Part 7 Monte Carlo Simulation", is_viva=True)

    # =========================================================================
    # SECTION 9: PART 8 - 3D MULTI-COMMODITY TRAJECTORY SIMULATION
    # =========================================================================
    add_custom_heading(doc, "Section 9: Part 8 - 3D Multi-Commodity Trajectory Simulation & Animation", level=1)
    
    add_body_paragraph(doc, 
        "Following Lab Day 8, Part 8 implements a dynamic 3D phase-space trajectory model and continuous animation capturing the joint co-movements of rice, lentils, and palm oil.",
        bold_prefix="Module Summary: "
    )

    add_callout(doc, [
        "Slide Title: Part 8 - 3D Multi-Commodity Trajectory Simulation (Lab Day 8)",
        "1. Objective: Simulate and animate the joint 3D phase-space equilibrium trajectory of the three primary food staples.",
        "2. Coordinate Axis Assignment:",
        "   - X-Axis: Coarse Rice Ramadan Surge (%).",
        "   - Y-Axis: Masur Lentils Ramadan Surge (%).",
        "   - Z-Axis: Palm Oil Ramadan Surge (%).",
        "3. Implementation Architecture: Constructed using mpl_toolkits.mplot3d (Axes3D) and matplotlib.animation (FuncAnimation).",
        "4. Analytical Insight: Captures simultaneous multi-commodity equilibrium shifts during seasonal shocks, overcoming the limitations of isolated 2D charts."
    ], title="Slide 8 Outline: Key Presentation Bullet Points", is_viva=False)

    add_callout(doc, [
        "\"Finally, in Part 8, we engineered a 3D dynamic phase-space trajectory simulation as specified in Lab Day 8.\"",
        "",
        "\"Traditional agricultural economic analyses rely on isolated 2D charts, which obscure cross-commodity interactions. We mapped Coarse Rice to the X-axis, Masur Lentils to the Y-axis, and Palm Oil to the Z-axis, creating a continuous three-dimensional state space.\"",
        "",
        "\"Using Matplotlib's Axes3D and FuncAnimation, we animated 100 parametric time-steps simulating the multi-commodity equilibrium cycle. The animation clearly illustrates how price shocks in one staple interact with substitute goods, providing an interactive, publication-grade visualization of complex market dynamics.\""
    ], title="Verbatim Speaking Script: Part 8 3D Animation", is_viva=False)

    add_custom_heading(doc, "Expected Viva Voce Questions & Answers: Part 8 3D Trajectory Simulation", level=2)

    add_callout(doc, [
        "Question 1: What is the analytical value of visualizing commodity surges in a 3D phase space?",
        "Answer: In real markets, consumer substitution and shared distribution logistics create interlinked dynamics. A 3D phase-space plot illustrates the system's state vector simultaneously, showing whether price movements form stable cyclical orbits or destabilize into divergent corners of the phase space.",
        "",
        "Question 2: Which technical libraries and functions powered the animation?",
        "Answer: We utilized mpl_toolkits.mplot3d for 3D axis projection and matplotlib.animation.FuncAnimation to update the line and marker coordinates iteratively across 100 sequential frames."
    ], title="Viva Defense: Part 8 3D Simulation", is_viva=True)

    # =========================================================================
    # SECTION 10: CONCLUSION & VIVA DEFENSE STRATEGY
    # =========================================================================
    add_custom_heading(doc, "Section 10: Conclusion, Limitations & Viva Defense Strategy", level=1)
    
    add_body_paragraph(doc, 
        "A structured closing speech summarizing headline findings and strategic rules for maintaining composure and academic rigor during external viva examinations.",
        bold_prefix="Defense Strategy: "
    )

    add_callout(doc, [
        "\"To conclude, our simulation and modeling investigation provides an empirical, data-driven perspective on Bangladesh's Ramadan commodity markets, bridging the gap between public perception and statistical reality.\"",
        "",
        "\"Our primary findings demonstrate that while rice surges average a modest +1.07%, lentils experience persistent upward pressure (+1.94%) with significant variance. Although aggregate t-tests indicate no systemic macro-decoupling (p > 0.05), Monte Carlo simulations establish a 10.5% probability of acute rice price spikes exceeding 10%.\"",
        "",
        "\"Study limitations include the 11-day annual lunar calendar drift and reliance on nominal prices. Nonetheless, our computational model offers an actionable decision-support platform for food security planners and market regulators.\"",
        "",
        "\"Thank you very much for your time and attention. We are now ready for your questions.\""
    ], title="Verbatim Speaking Script: Presentation Concluding Speech", is_viva=False)

    add_custom_heading(doc, "Golden Rules for Acing the Viva Voce Examination", level=2)

    add_callout(doc, [
        "1. Active Listening: Allow the examiner to fully conclude their question. Pause for 2 seconds to structure your thoughts before responding.",
        "2. Couple Concepts with Formulations: Never give bare 'yes' or 'no' responses. Always articulate the underlying formula (e.g., Bessel's correction ddof=1, pooled variance formula, or Chi-Square summation) and reference the specific NumPy / SciPy implementation.",
        "3. Handling Provocative Questions:",
        "   - Examiner Challenge: 'Your p-values are above 0.05, so did your project fail to prove price surges?'",
        "   - Confident Defense: 'On the contrary, sir. Failing to reject the null hypothesis is an important scientific finding. It disproves the common myth of systemic hyperinflation across all food staples, proving that price risks are concentrated in specific supply chains like lentils. This allows policymakers to avoid wasteful broad market interventions and focus resources precisely where volatility occurs.'",
        "4. Professional Candor: If asked about an obscure mathematical edge-case not covered in the project, respond with composure: 'While that specific parameter was not incorporated into our current simulation scope, our modular Python architecture easily accommodates it for future sensitivity analysis.'"
    ], title="Viva Defense: Strategic Guidelines for Full Marks", is_viva=True)

    # Save Document
    doc.save(OUTPUT_DOCX)
    print(f"[SUCCESS] English Document generated successfully at: {OUTPUT_DOCX}")

    # Typography & Punctuation Validation Check (Anti-Long Hyphen Standard)
    validate_typography(OUTPUT_DOCX)


def validate_typography(docx_path):
    """
    Ensure the generated document strictly complies with the Punctuation Rule:
    Zero em-dashes (U+2014), en-dashes (U+2013), or horizontal bars (U+2015).
    """
    doc = docx.Document(docx_path)
    forbidden = ["\u2014", "\u2013", "\u2015"]
    violations = []
    
    for p_idx, p in enumerate(doc.paragraphs):
        for char in forbidden:
            if char in p.text:
                violations.append((f"Paragraph {p_idx}", char, p.text[:60]))
                
    for t_idx, table in enumerate(doc.tables):
        for r_idx, row in enumerate(table.rows):
            for c_idx, cell in enumerate(row.cells):
                for p in cell.paragraphs:
                    for char in forbidden:
                        if char in p.text:
                            violations.append((f"Table {t_idx} Row {r_idx} Col {c_idx}", char, p.text[:60]))

    if violations:
        print(f"[WARNING] Found {len(violations)} punctuation standard violations:")
        for v in violations:
            print(f"  - {v[0]}: forbidden character {repr(v[1])} in: {v[2]}")
        raise ValueError("Punctuation validation failed: Long hyphens detected!")
    else:
        print("[VERIFIED] Zero em-dashes or en-dashes found. Full typography standard compliance confirmed!")


if __name__ == "__main__":
    build_document()


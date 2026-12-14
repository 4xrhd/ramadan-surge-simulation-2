"""
Generate CSE413_Theory_and_Concepts_Guide.pdf using ReportLab and Arial TrueType fonts.
Renders all mathematical equations cleanly with embedded high-resolution formulas,
proper typographic symbols (Greek letters, sub/superscripts), and zero raw LaTeX/markdown artifacts.
Explains:
1. What the Dataset is About (Origins, Scope, Commodities, Lunar Calendar Shift)
2. How We Worked with the Data (Data Engineering, Surge Formulation, Returns, Linear Algebra, Hypothesis Testing, Chi-Square, Monte Carlo, 3D Trajectory)
3. What We Could Have Done with the Datasets (Future Work: SARIMAX/Climate, Real CPI Adjustment, Copula Tail Risk, Spatial District Transmission, Deep Learning LSTM/TFT, TCB OMS Policy Simulation)
4. Detailed Technical Deep-Dives: Eigenvalues/Vectors, Characteristic Polynomials, Normal Distributions & Histograms, Significance Level & Degrees of Freedom, Exact Datasets Rationale, Sample Variance & Bessel's Correction, 95% Confidence Interval, Master Summary Table.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable, Image
)
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping

# -------------------------------------------------------------
# Resolve Workspace Paths
# -------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent if (SCRIPT_DIR.parent / "data").exists() else SCRIPT_DIR
OUTPUTS_DIR = PROJECT_ROOT / "outputs"
FIGURES_DIR = OUTPUTS_DIR / "figures"
FORMULAS_DIR = FIGURES_DIR / "formulas"
OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)
FORMULAS_DIR.mkdir(parents=True, exist_ok=True)

# -------------------------------------------------------------
# 1. Register TrueType Fonts for Clean Math & Unicode Symbols
# -------------------------------------------------------------
font_dir = "C:/Windows/Fonts"
if os.path.exists(f"{font_dir}/arial.ttf"):
    pdfmetrics.registerFont(TTFont('Arial', f'{font_dir}/arial.ttf'))
    pdfmetrics.registerFont(TTFont('Arial-Bold', f'{font_dir}/arialbd.ttf'))
    pdfmetrics.registerFont(TTFont('Arial-Italic', f'{font_dir}/ariali.ttf'))
    pdfmetrics.registerFont(TTFont('Arial-BoldItalic', f'{font_dir}/arialbi.ttf'))
    addMapping('Arial', 0, 0, 'Arial')
    addMapping('Arial', 1, 0, 'Arial-Bold')
    addMapping('Arial', 0, 1, 'Arial-Italic')
    addMapping('Arial', 1, 1, 'Arial-BoldItalic')
    BASE_FONT = 'Arial'
    BOLD_FONT = 'Arial-Bold'
    ITALIC_FONT = 'Arial-Italic'
else:
    BASE_FONT = 'Helvetica'
    BOLD_FONT = 'Helvetica-Bold'
    ITALIC_FONT = 'Helvetica-Oblique'

# -------------------------------------------------------------
# 2. Pre-render High-Resolution Mathematical Equation Images
# -------------------------------------------------------------
formula_definitions = {
    'pop_var': (r'$\sigma^2 = \frac{1}{N} \sum_{i=1}^N (x_i - \bar{x})^2$', 140, 26),
    'sample_var': (r'$s^2 = \frac{1}{n - 1} \sum_{i=1}^n (x_i - \bar{x})^2$', 170, 26),
    'eigen_eq': (r'$\mathbf{A} \mathbf{v} = \lambda \mathbf{v}$', 110, 22),
    'char_eq': (r'$\det(\mathbf{A} - \lambda \mathbf{I}) = 0$', 135, 22),
    'one_samp_t': (r'$t = \frac{\bar{x} - \mu_0}{s / \sqrt{n}}$', 120, 26),
    'pooled_var': (r'$s_p^2 = \frac{(n_1 - 1)s_1^2 + (n_2 - 1)s_2^2}{n_1 + n_2 - 2}$', 210, 28),
    'std_err': (r'$\mathrm{SE} = \sqrt{s_p^2 \left(\frac{1}{n_1} + \frac{1}{n_2}\right)}$', 150, 28),
    'chi_square': (r'$\chi^2 = \sum_{i=1}^k \frac{(O_i - E_i)^2}{E_i}$', 135, 26),
    'ci_formula': (r'$\mathrm{CI}_{95\%} = (\bar{x}_1 - \bar{x}_2) \pm t_{0.025, \, \mathrm{df}} \times \mathrm{SE}$', 210, 24),
    'baseline_price': (r'$P_{\mathrm{baseline}} = \frac{P_{m-1} + P_{m-2}}{2}$', 150, 26),
    'surge_formula': (r'$\mathrm{Surge} = \frac{P_{\mathrm{flag}} - P_{\mathrm{baseline}}}{P_{\mathrm{baseline}}}$', 170, 26),
    'log_return': (r'$R_t = \ln(P_t) - \ln(P_{t-1}) = \ln\left(\frac{P_t}{P_{t-1}}\right)$', 200, 24),
    'mc_estimator': (r'$\hat{P}(\mathrm{Surge} > \theta) = \frac{1}{N} \sum_{i=1}^N \mathbf{I}(X_i > \theta)$', 200, 26)
}

for name, (eq_tex, w, h) in formula_definitions.items():
    fig = plt.figure(figsize=(w / 35.0, h / 20.0))
    fig.text(0.5, 0.5, eq_tex, size=15, ha='center', va='center', color='#1A365D')
    plt.axis('off')
    path = FORMULAS_DIR / f"{name}.png"
    plt.savefig(path, dpi=300, bbox_inches='tight', transparent=True)
    plt.close()

# -------------------------------------------------------------
# 3. Page Canvas with Running Header & Dynamic Page Count
# -------------------------------------------------------------
class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        self.setFont(BASE_FONT, 8)
        self.setFillColor(colors.HexColor("#555555"))
        # Header (pages > 1)
        if self._pageNumber > 1:
            self.drawString(54, 755, "CSE 413: Simulation and Modeling | Theoretical Foundations & Concepts Guide")
            self.setStrokeColor(colors.HexColor("#D0D7DE"))
            self.setLineWidth(0.5)
            self.line(54, 747, 558, 747)

        # Footer
        page_text = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(558, 36, page_text)
        self.drawString(54, 36, "UITS CSE Department | Course Teacher: Audity Ghosh")
        self.setStrokeColor(colors.HexColor("#D0D7DE"))
        self.setLineWidth(0.5)
        self.line(54, 48, 558, 48)
        self.restoreState()


# -------------------------------------------------------------
# 4. Document Assembly
# -------------------------------------------------------------
def build_pdf(filename=None):
    if filename is None:
        filename = str(OUTPUTS_DIR / "CSE413_Theory_and_Concepts_Guide.pdf")

    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName=BOLD_FONT,
        fontSize=18,
        leading=22,
        textColor=colors.HexColor("#1A365D"),
        spaceAfter=3
    )

    subtitle_style = ParagraphStyle(
        'DocSubTitle',
        parent=styles['Normal'],
        fontName=BASE_FONT,
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#2B6CB0"),
        spaceAfter=8
    )

    meta_style = ParagraphStyle(
        'MetaStyle',
        parent=styles['Normal'],
        fontName=BASE_FONT,
        fontSize=8,
        leading=11.5,
        textColor=colors.HexColor("#4A5568")
    )

    h1_style = ParagraphStyle(
        'Heading1_Custom',
        parent=styles['Heading1'],
        fontName=BOLD_FONT,
        fontSize=11.5,
        leading=15,
        textColor=colors.HexColor("#1A365D"),
        spaceBefore=11,
        spaceAfter=3,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'Heading2_Custom',
        parent=styles['Heading2'],
        fontName=BOLD_FONT,
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#2C5282"),
        spaceBefore=7,
        spaceAfter=2,
        keepWithNext=True
    )

    body_style = ParagraphStyle(
        'Body_Custom',
        parent=styles['Normal'],
        fontName=BASE_FONT,
        fontSize=8.5,
        leading=12.5,
        textColor=colors.HexColor("#2D3748"),
        spaceAfter=4
    )

    bullet_style = ParagraphStyle(
        'Bullet_Custom',
        parent=styles['Normal'],
        fontName=BASE_FONT,
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#2D3748"),
        leftIndent=12,
        firstLineIndent=-8,
        spaceAfter=2.5
    )

    code_style = ParagraphStyle(
        'CodeStyle',
        parent=styles['Normal'],
        fontName='Courier',
        fontSize=7.8,
        leading=10.5,
        textColor=colors.HexColor("#805AD5"),
        spaceBefore=1,
        spaceAfter=1
    )

    callout_style = ParagraphStyle(
        'CalloutText',
        parent=styles['Normal'],
        fontName=BASE_FONT,
        fontSize=8,
        leading=11.5,
        textColor=colors.HexColor("#2A4365")
    )

    table_cell_style = ParagraphStyle(
        'TableCell',
        parent=styles['Normal'],
        fontName=BASE_FONT,
        fontSize=7.8,
        leading=10,
        textColor=colors.HexColor("#2D3748")
    )

    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName=BOLD_FONT,
        fontSize=8,
        leading=10.5,
        textColor=colors.white
    )

    caption_style = ParagraphStyle(
        'CaptionStyle',
        parent=styles['Normal'],
        fontName=ITALIC_FONT,
        fontSize=7.5,
        leading=9.5,
        alignment=1, # Centered
        textColor=colors.HexColor("#718096"),
        spaceAfter=4
    )

    story = []

    def make_code_box(code_text):
        p = Paragraph(code_text.replace("\n", "<br/>").replace(" ", "&nbsp;"), code_style)
        t = Table([[p]], colWidths=[504])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#EDF2F7")),
            ('BOX', (0, 0), (-1, -1), 0.75, colors.HexColor("#CBD5E0")),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        return t

    def make_callout_box(title, text):
        content = [
            Paragraph(f"<b>{title}</b>", ParagraphStyle('CTitle', parent=callout_style, fontName=BOLD_FONT)),
            Spacer(1, 2),
            Paragraph(text, callout_style)
        ]
        t = Table([[content]], colWidths=[504])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#EBF8FF")),
            ('LINELEFT', (0, 0), (-1, -1), 3.5, colors.HexColor("#3182CE")),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#BEE3F8")),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
            ('RIGHTPADDING', (0, 0), (-1, -1), 8),
            ('TOPPADDING', (0, 0), (-1, -1), 3),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ]))
        return t

    def make_display_equation(name, width=170, height=26, caption=None):
        path = FORMULAS_DIR / f"{name}.png"
        if not path.exists():
            return Spacer(1, 1)
        im = Image(str(path), width=width, height=height)
        content = [im]
        if caption:
            content.append(Spacer(1, 1.5))
            content.append(Paragraph(caption, caption_style))
        t = Table([[content]], colWidths=[504])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
            ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('TOPPADDING', (0, 0), (-1, -1), 2.5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 2.5),
        ]))
        return t

    # ---------------------------------------------------------
    # COVER / HEADER
    # ---------------------------------------------------------
    story.append(Paragraph("Simulation &amp; Modeling Theory and Concepts Guide", title_style))
    story.append(Paragraph("Dataset Architecture, Applied Methodologies, Theoretical Proofs, and Code Rationales", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#2B6CB0"), spaceAfter=6))

    meta_table_data = [
        [
            Paragraph("<b>Course Code:</b> CSE 413<br/><b>Course Title:</b> Simulation and Modeling<br/><b>Academic Level / Term:</b> 4/1 (Credit Hour: 3)", meta_style),
            Paragraph("<b>Course Teacher:</b> Audity Ghosh, Lecturer<br/><b>Department:</b> Computer Science and Engineering<br/><b>Institution:</b> UITS, Dhaka, Bangladesh", meta_style)
        ]
    ]
    meta_table = Table(meta_table_data, colWidths=[252, 252])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor("#F7FAFC")),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
        ('PADDING', (0, 0), (-1, -1), 5),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 6))

    # =========================================================================
    # PART I: DATASET ARCHITECTURE, METHODOLOGY, AND ADVANCED EXTENSIONS
    # =========================================================================
    story.append(Paragraph("Part I: Dataset Architecture, Applied Methodology &amp; Advanced Extensions", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.75, color=colors.HexColor("#CBD5E0"), spaceAfter=4))

    # ---------------------------------------------------------
    # SECTION A: WHAT THE DATASET IS ABOUT
    # ---------------------------------------------------------
    story.append(Paragraph("A. What the Dataset Is About", h2_style))
    story.append(Paragraph(
        "<b>Origin and Provenance:</b> The empirical dataset originates from the <b>United Nations World Food Programme (WFP) Vulnerability Analysis and Mapping (VAM)</b> database for Bangladesh. It encompasses over <b>20 continuous years (2006 to 2026)</b> of monthly retail food price monitoring across retail markets.",
        body_style
    ))
    story.append(Paragraph(
        "<b>The 4 Staple Food Commodities:</b> The study focuses strictly on the 4 pillar commodities of the Bangladeshi diet:",
        body_style
    ))
    story.append(Paragraph("• <b>Coarse Rice (BDT/kg):</b> The primary caloric staple consumed daily by over 170 million people; directly drives consumer inflation perceptions.", bullet_style))
    story.append(Paragraph("• <b>Masur Lentils (BDT/kg):</b> The dominant plant-based protein source across low- and middle-income households; exhibits severe supply vulnerability to import costs.", bullet_style))
    story.append(Paragraph("• <b>Palm Oil (BDT/L):</b> The primary cooking oil utilized for deep frying festive items (Piaju, Beguni, Jalebi) during daily Iftar meals throughout Ramadan.", bullet_style))
    story.append(Paragraph("• <b>Wheat Flour / Atta (BDT/kg):</b> The secondary staple grain, heavily utilized for morning and late-night Sehri meals (Roti, Paratha).", bullet_style))

    story.append(Paragraph(
        "<b>Market Geographies:</b> The dataset tracks two distinct price series: <b>Dhaka Division</b> (representing the metropolitan urban consumer demand hub) and the <b>National Series</b> (the aggregate weighted average across rural and district wholesale markets).",
        body_style
    ))
    story.append(Paragraph(
        "<b>The Lunar Calendar Shift (The Hijri Dilemma):</b> Unlike Western holidays (e.g., Christmas) that remain fixed in the Gregorian calendar, Ramadan follows the Islamic lunar calendar (Hijri). A lunar year contains approximately 354 days—<b>10 to 12 days shorter than the solar year</b>. Consequently, Ramadan continuously migrates backward across the Gregorian seasons (from October in 2006, through August in 2011, June in 2016, April in 2022, down to February in 2026). Standard fixed-month seasonal time-series models fail completely because Ramadan never occurs in the same Gregorian month across successive years. Our dataset solves this by algorithmically mapping each year's Ramadan start date to its corresponding Gregorian <i>Flag Month</i>.",
        body_style
    ))
    story.append(Spacer(1, 4))

    # ---------------------------------------------------------
    # SECTION B: HOW WE WORKED WITH THE DATA
    # ---------------------------------------------------------
    story.append(Paragraph("B. How We Worked with the Data (End-to-End Methodology)", h2_style))
    story.append(Paragraph(
        "Our data processing and simulation workflow was executed in 7 structured mathematical stages:",
        body_style
    ))
    story.append(Paragraph(
        "<b>1. Data Engineering &amp; Imputation:</b> Raw WFP tables were parsed, pivoted into regular monthly time series, and inspected for missing or unrecorded price points. Missing observations were imputed using linear temporal interpolation and logged into an audit trail.",
        body_style
    ))
    story.append(Paragraph(
        "<b>2. Ramadan Surge Formulation:</b> To isolate the festival demand effect from ongoing background inflation, we established a <b>Pre-Ramadan Baseline Price</b> computed as the arithmetic mean of the two months immediately preceding Ramadan:",
        body_style
    ))
    story.append(make_display_equation('baseline_price', width=150, height=26, caption="Pre-Ramadan Baseline Price (Average of Preceding 2 Months)"))
    story.append(Paragraph(
        "The fractional surge metric measures the relative price change during the Ramadan Flag Month relative to this baseline:",
        body_style
    ))
    story.append(make_display_equation('surge_formula', width=170, height=26, caption="Ramadan Price Surge Formulation"))
    story.append(Paragraph(
        "<b>3. Monthly Log Returns:</b> For standard time-series analysis, continuous compounding percentage returns were computed via natural logarithms, ensuring symmetric upward and downward price movements:",
        body_style
    ))
    story.append(make_display_equation('log_return', width=200, height=24, caption="Continuously Compounded Monthly Log Return"))
    story.append(Paragraph(
        "<b>4. Linear Algebra &amp; System Stability:</b> We constructed a 4×4 cross-commodity correlation matrix <i>A</i>. We computed its matrix rank (rank = 4), determinant (det &gt; 0), and eigenvalues (all strictly &gt; 0). This confirmed that matrix <i>A</i> is <b>positive-definite</b> and has full rank—proving that no commodity is a redundant linear clone of another and ensuring mathematical stability for multi-asset simulation.",
        body_style
    ))
    story.append(Paragraph(
        "<b>5. Inferential Hypothesis Testing:</b> We executed One-Sample t-Tests to determine if Ramadan surges are significantly greater than zero, and Two-Sample Pooled t-Tests to test whether price returns during Ramadan flag months differ significantly from non-Ramadan months.",
        body_style
    ))
    story.append(Paragraph(
        "<b>6. Chi-Square Goodness-of-Fit Tests:</b> We discretized empirical surges into equal-probability and equal-width bins, testing observed frequency distributions against hypothesized Normal and Uniform models at <i>α</i> = 0.05.",
        body_style
    ))
    story.append(Paragraph(
        "<b>7. Monte Carlo Simulation &amp; 3D Trajectory Animation:</b> We fitted Gaussian parameters (<i>μ, σ</i>) to empirical surges, simulated <i>N</i> = 50,000 synthetic festival scenarios to calculate the tail risk probability of extreme price spikes (&gt; 10%), verified Law of Large Numbers convergence across sample sizes, and generated dynamic 3D phase-space trajectory animations.",
        body_style
    ))
    story.append(Spacer(1, 4))

    # ---------------------------------------------------------
    # SECTION C: WHAT WE COULD HAVE DONE WITH THE DATASETS
    # ---------------------------------------------------------
    story.append(Paragraph("C. What We Could Have Done with Those Datasets (Future Work / Advanced Extensions)", h2_style))
    story.append(Paragraph(
        "While our project solved the core simulation, linear algebra, and hypothesis testing requirements of CSE 413, a 20-year retail price dataset offers enormous potential for advanced econometric and machine learning extensions:",
        body_style
    ))

    future_data = [
        [
            Paragraph("<b>Advanced Technique</b>", table_header_style),
            Paragraph("<b>Theoretical Rationale</b>", table_header_style),
            Paragraph("<b>Potential Applied Impact in Bangladesh</b>", table_header_style)
        ],
        [
            Paragraph("<b>1. SARIMAX with Exogenous Regressors</b>", table_cell_style),
            Paragraph("Incorporate external variables such as international crude palm oil benchmarks (Malaysia MDEX), monsoon rainfall anomalies, diesel transport fuel prices, and exchange rate fluctuations (USD/BDT).", table_cell_style),
            Paragraph("Enables 6-month ahead predictive forecasting separating international import cost-push shocks from domestic festive demand.", table_cell_style)
        ],
        [
            Paragraph("<b>2. Real CPI Inflation Adjustment</b>", table_cell_style),
            Paragraph("Deflate nominal BDT price series using the Bangladesh Bureau of Statistics (BBS) monthly Consumer Price Index (CPI) to compute real commodity prices.", table_cell_style),
            Paragraph("Disentangles true food supply-demand pressures from general monetary currency devaluation over the 20-year span.", table_cell_style)
        ],
        [
            Paragraph("<b>3. Copula Non-Linear Tail Risk Modeling</b>", table_cell_style),
            Paragraph("Linear Pearson correlation measures average co-movement. Fitting Gumbel or Student's t-copulas models asymmetric tail dependence.", table_cell_style),
            Paragraph("Accurately quantifies the catastrophic joint probability that Rice, Oil, and Lentils all experience simultaneous severe price spikes.", table_cell_style)
        ],
        [
            Paragraph("<b>4. Spatial Price Transmission &amp; Arbitrage</b>", table_cell_style),
            Paragraph("Model spatial vector autoregression (S-VAR) tracing price shocks from port hubs (Chittagong) and agricultural divisions (Rangpur, Dinajpur) to wholesale centers (Dhaka Kawran Bazar).", table_cell_style),
            Paragraph("Detects highway logistics bottlenecks, river transport delays, and middleman hoarding behavior across districts.", table_cell_style)
        ],
        [
            Paragraph("<b>5. Deep Learning Sequence Models (LSTM / TFT)</b>", table_cell_style),
            Paragraph("Deploy Long Short-Term Memory (LSTM) networks or Temporal Fusion Transformers (TFT) with multi-head attention over multi-horizon time steps.", table_cell_style),
            Paragraph("Captures complex non-linear lag dependencies and festive consumer hoarding dynamics leading up to Eid-ul-Fitr.", table_cell_style)
        ],
        [
            Paragraph("<b>6. Agent-Based Market Intervention Simulation</b>", table_cell_style),
            Paragraph("Build a discrete-event agent-based simulation modeling Trading Corporation of Bangladesh (TCB) Open Market Sales (OMS) trucks and consumer queues.", table_cell_style),
            Paragraph("Enables government policymakers to simulate exactly how many metric tons of subsidized rice/oil must be released to crush speculative cartels.", table_cell_style)
        ],
    ]
    ft = Table(future_data, colWidths=[110, 204, 190])
    ft.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1A365D")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
        ('PADDING', (0, 0), (-1, -1), 3.5),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(ft)
    story.append(Spacer(1, 8))

    # =========================================================================
    # PART II: THEORETICAL DEEP-DIVES & CODE IMPLEMENTATIONS
    # =========================================================================
    story.append(Paragraph("Part II: Mathematical Foundations &amp; Code Rationale Deep-Dives", h1_style))
    story.append(HRFlowable(width="100%", thickness=0.75, color=colors.HexColor("#CBD5E0"), spaceAfter=4))

    # ---------------------------------------------------------
    # SECTION 1: EIGENVALUES & EIGENVECTORS
    # ---------------------------------------------------------
    story.append(Paragraph("1. Eigenvalues and Eigenvectors in Matrix Transformations", h1_style))
    story.append(Paragraph(
        "In simulation and data science, matrices represent systems of relationships. When you multiply a matrix by a vector, it typically turns, stretches, or compresses the vector. However, certain special vectors maintain their direction completely—they only get scaled.",
        body_style
    ))
    story.append(make_code_box("eigenvalues, eigenvectors = np.linalg.eig(A)"))
    story.append(Spacer(1, 2))
    story.append(Paragraph(
        "<b>What is an Eigenvector in Simple English?</b><br/>"
        "An <b>eigenvector</b> is a special direction in the matrix space that does <i>not</i> rotate or veer off its path when the transformation matrix <i>A</i> is applied. Imagine pulling a rubber band straight out along an axis: it gets longer or shorter, but it stays perfectly on that axis. That axis is the eigenvector.",
        body_style
    ))
    story.append(Paragraph(
        "<b>What is an Eigenvalue?</b><br/>"
        "The <b>eigenvalue (<i>λ</i>)</b> is the scale factor showing <i>how much</i> the eigenvector stretches or shrinks. Mathematically, this satisfies the fundamental identity:",
        body_style
    ))
    story.append(make_display_equation('eigen_eq', width=110, height=22, caption="Fundamental Eigenvalue Identity"))
    story.append(Paragraph(
        "If <i>λ</i> = 2, the vector doubles in length along that direction. If <i>λ</i> = 0.5, it shrinks by half.",
        body_style
    ))

    # Add heatmap image
    heatmap_img = FIGURES_DIR / "dhaka_correlation_heatmap.png"
    if heatmap_img.exists():
        story.append(Spacer(1, 2))
        story.append(Image(str(heatmap_img), width=180, height=155))
        story.append(Paragraph("Figure 1: Heatmap of Dhaka Commodity Correlation Matrix A (Rice, Lentils, Palm Oil, Wheat).", caption_style))

    story.append(make_callout_box(
        "Why It Matters in Our Ramadan Simulation (Feature Selection &amp; System Stability)",
        "In our project, Matrix <i>A</i> is the correlation matrix of 4 staple food commodities (Rice, Lentils, Palm Oil, Wheat). "
        "We computed eigenvalues: <b>[1.5943, 1.0235, 0.7836, 0.5987]</b>. Notice that <b>all eigenvalues are strictly positive (&gt; 0)</b>. "
        "This proves mathematically that Matrix <i>A</i> is <b>positive-definite</b> and has <b>full rank (rank = 4)</b>. "
        "In simulation modeling, positive-definite matrices guarantee that price variance can never be negative and that no commodity is a redundant linear clone of another (essential for PCA and multi-commodity simulation)."
    ))
    story.append(Spacer(1, 6))

    # ---------------------------------------------------------
    # SECTION 2: CHARACTERISTIC POLYNOMIAL
    # ---------------------------------------------------------
    story.append(Paragraph("2. Characteristic Polynomial and Finding Roots", h1_style))
    story.append(make_code_box("char_poly = np.poly(A)\nroots = np.roots(char_poly)"))
    story.append(Spacer(1, 2))
    story.append(Paragraph(
        "<b>Where Does the Characteristic Polynomial Come From?</b><br/>"
        "To find the eigenvalues without guessing, we rearrange the eigenvector equation <i>A · v = λ · v</i> into: "
        "<b>(<i>A - λ · I</i>) · <i>v</i> = 0</b>, where <i>I</i> is the identity matrix. "
        "For a non-zero vector <i>v</i> to satisfy this equation, the determinant of the transformation matrix must equal zero:",
        body_style
    ))
    story.append(make_display_equation('char_eq', width=135, height=22, caption="Characteristic Equation"))
    story.append(Paragraph(
        "Expanding this determinant produces an algebraic polynomial in terms of <i>λ</i>, known as the <b>characteristic polynomial</b>.",
        body_style
    ))
    story.append(Paragraph(
        "<b>Why do we calculate both <font face='Courier'><b>np.poly(A)</b></font> and <font face='Courier'><b>np.roots()</b></font>?</b>",
        body_style
    ))
    story.append(Paragraph(
        "• <b><font face='Courier'><b>np.poly(A)</b></font>:</b> Computes the exact polynomial coefficients. In our project, it yielded: "
        "<i>λ</i><sup>4</sup> - 4<i>λ</i><sup>3</sup> + 5.7192<i>λ</i><sup>2</sup> - 3.4835<i>λ</i> + 0.7655 = 0.",
        bullet_style
    ))
    story.append(Paragraph(
        "• <b><font face='Courier'><b>np.roots(char_poly)</b></font>:</b> Solves for the roots where this polynomial equals zero: "
        "<b>[1.5943, 1.0235, 0.7836, 0.5987]</b>—<b>strictly identical to the eigenvalues from <font face='Courier'><b>np.linalg.eig(A)</b></font></b>.",
        bullet_style
    ))
    story.append(Paragraph(
        "• <b>Analytical Purpose:</b> Calculating characteristic roots provides an analytical verification check that validates the numerical linear algebra routines.",
        bullet_style
    ))
    story.append(Spacer(1, 6))

    # ---------------------------------------------------------
    # SECTION 3: PROBABILITY DISTRIBUTIONS & HISTOGRAMS
    # ---------------------------------------------------------
    story.append(Paragraph("3. Normal Distributions: Standard Normal vs. Fitted Normal", h1_style))
    story.append(make_code_box(
        "# Standard Normal (mean=0, std=1)\n"
        "SNormalValues = np.random.randn(100000)\n\n"
        "# Fitted Normal for Ramadan Commodity Surges\n"
        "NormalValues = np.random.normal(mean=0.0107, std=0.0712, size=10000)"
    ))
    story.append(Spacer(1, 2))
    story.append(Paragraph(
        "<b>1. Standard Normal Distribution (<font face='Courier'><b>np.random.randn</b></font>):</b> Generates random values from the universal standard Gaussian curve, where the center (mean <i>μ</i>) is exactly 0 and the spread (standard deviation <i>σ</i>) is 1. It is the idealized mathematical template.",
        body_style
    ))
    story.append(Paragraph(
        "<b>2. Fitted Normal Distribution (<font face='Courier'><b>np.random.normal</b></font>):</b> In the real world, commodity prices do not center at 0 with standard deviation 1. We take real empirical data from the market (e.g., Coarse Rice historical Ramadan surges), measure its real average (<i>μ</i> = 0.0107 or +1.07%) and real variation (<i>σ</i> = 0.0712 or 7.12%), and feed these parameters into <font face='Courier'><b>np.random.normal(mean, std, N)</b></font>. This generates thousands of realistic synthetic price scenarios that accurately replicate Bangladesh market behavior.",
        body_style
    ))
    story.append(Spacer(1, 3))

    story.append(Paragraph("Histograms: Real Frequency vs. Normalized Density", h2_style))
    story.append(make_code_box(
        "# Real Frequency Histogram\n"
        "plt.hist(NormalValues, bins=50, alpha=0.75, color='blue', edgecolor='black')\n\n"
        "# Normalized Density Histogram\n"
        "plt.hist(NormalValues, density=True, bins=50, alpha=0.5, color='blue', edgecolor='black')"
    ))
    story.append(Spacer(1, 2))
    story.append(Paragraph(
        "<b>Why two different histogram modes?</b>",
        body_style
    ))
    story.append(Paragraph(
        "• <b>Real Frequency (<font face='Courier'><b>density=False</b></font>, default):</b> The vertical Y-axis shows the <i>raw count</i> of simulated instances (e.g., '3,200 simulated trials had a surge between 0% and 2%'). It tells you absolute frequency.",
        bullet_style
    ))
    story.append(Paragraph(
        "• <b>Normalized Density (<font face='Courier'><b>density=True</b></font>):</b> The vertical Y-axis is re-scaled so that the <i>total area under all bars equals 1.0 (100% probability)</i>. This converts raw counts into probability density, allowing you to directly overlay a continuous theoretical Gaussian curve on top of the bars to visually test if the simulation matches theory.",
        bullet_style
    ))
    story.append(Paragraph(
        "• <b><font face='Courier'><b>bins=50</b></font>:</b> Divides the continuous surge range into 50 equal-width intervals. 50 bins provides an optimal balance: narrow enough to reveal the peak, wide enough to prevent empty ragged gaps.",
        bullet_style
    ))
    story.append(Paragraph(
        "• <b><font face='Courier'><b>alpha=0.75</b></font> &amp; <font face='Courier'><b>edgecolor='black'</b></font>:</b> <font face='Courier'><b>alpha=0.75</b></font> provides 75% opacity (slight transparency) so background gridlines remain visible; <font face='Courier'><b>edgecolor='black'</b></font> draws crisp outlines separating neighboring bars.",
        bullet_style
    ))

    hist_img = FIGURES_DIR / "surge_histogram_density.png"
    if hist_img.exists():
        story.append(Spacer(1, 2))
        story.append(Image(str(hist_img), width=240, height=120))
        story.append(Paragraph("Figure 2: Normalized Density Histogram (<font face='Courier'>density=True</font>, 50 bins, blue bars) overlaid with theoretical curve.", caption_style))

    story.append(Spacer(1, 6))

    # ---------------------------------------------------------
    # SECTION 4: HYPOTHESIS TESTING FOUNDATIONS
    # ---------------------------------------------------------
    story.append(Paragraph("4. Hypothesis Testing: Significance Level and Degrees of Freedom", h1_style))
    story.append(Paragraph(
        "Hypothesis testing allows us to make scientific decisions: Did commodity prices rise during Ramadan due to a genuine structural surge, or was it just random month-to-month luck?",
        body_style
    ))
    story.append(Paragraph("Why Do We Use a Significance Level (<i>α</i> = 0.05)?", h2_style))
    story.append(Paragraph(
        "In empirical statistics, we can never be 100% certain because we only observe a sample of history, not every transaction that ever occurred. "
        "The <b>significance level (<i>α</i>)</b> is our chosen threshold for risk tolerance against making a <b>Type I Error (False Alarm)</b>—which is mistakenly declaring a Ramadan price surge exists when it was actually pure random chance.",
        body_style
    ))
    story.append(Paragraph(
        "Setting <b><i>α</i> = 0.05 (5%)</b> is the universal scientific standard. It establishes a strict rule: "
        "We will only reject the Null Hypothesis (<i>H</i><sub>0</sub>) if the probability of the data occurring by pure random chance (the <i>p-value</i>) is <b>less than 5% (<i>p</i> &lt; 0.05)</b>. "
        "If <i>p</i> &ge; 0.05, we conclude there is not enough evidence to reject <i>H</i><sub>0</sub>.",
        body_style
    ))
    story.append(Spacer(1, 2))

    story.append(Paragraph("What Are Degrees of Freedom (<i>df</i>) in Simple English?", h2_style))
    story.append(Paragraph(
        "<b>Degrees of Freedom (<i>df</i>)</b> represents the number of independent values in your dataset that are free to vary after calculating a summary statistic (like the mean).",
        body_style
    ))
    story.append(make_callout_box(
        "The 'Three Hats' Analogy for Degrees of Freedom",
        "Imagine you have 3 hats for 3 days (Monday, Tuesday, Wednesday). On Monday, you can choose any of the 3 hats (you have freedom). On Tuesday, you can choose from the remaining 2 hats. But on Wednesday, you HAVE to wear whichever hat is left—you have zero choice! Even though you had 3 hats, you only had <b>3 - 1 = 2 degrees of freedom</b>."
    ))
    story.append(Spacer(1, 2))
    story.append(Paragraph(
        "When estimating sample variance, the sum of deviations around the sample mean Σ(<i>x</i><sub>i</sub> - <i>x̄</i>) must always equal zero. Thus, once you know <i>n</i> - 1 values, the last value is locked in place. That is why <b><i>df</i> = <i>n</i> - 1</b>.",
        body_style
    ))
    story.append(Spacer(1, 6))

    # ---------------------------------------------------------
    # SECTION 5: TWO-SAMPLE DATASETS DEEP DIVE
    # ---------------------------------------------------------
    story.append(Paragraph("5. Deep Dive: Why Did We Use These Exact Datasets?", h1_style))
    story.append(make_code_box(
        "data1 = np.random.normal(-0.0025, 0.0450, 84)   # Ramadan flag months\n"
        "data2 = np.random.normal(0.0047, 0.0400, 868)   # Non-Ramadan months"
    ))
    story.append(Spacer(1, 2))
    story.append(Paragraph(
        "<b>Where do the numbers (-0.0025, 0.0450, 84) and (0.0047, 0.0400, 868) come from?</b><br/>"
        "These are NOT arbitrary guesses! They are the exact empirical market statistics extracted from the 20-year WFP Bangladesh retail price dataset across all 4 staple food commodities:",
        body_style
    ))

    dataset_table_data = [
        [
            Paragraph("<b>Parameter</b>", table_header_style),
            Paragraph("<b>Ramadan Months (<font face='Courier'>data1</font>)</b>", table_header_style),
            Paragraph("<b>Non-Ramadan Months (<font face='Courier'>data2</font>)</b>", table_header_style),
            Paragraph("<b>Real-World Economic Meaning</b>", table_header_style)
        ],
        [
            Paragraph("<b>Sample Size (<i>n</i>)</b>", table_cell_style),
            Paragraph("<b>84 observations</b>", table_cell_style),
            Paragraph("<b>868 observations</b>", table_cell_style),
            Paragraph("21 Ramadan years × 4 commodities = 84 points. 217 other months × 4 commodities = 868 points.", table_cell_style)
        ],
        [
            Paragraph("<b>Mean Monthly Return (<i>μ</i>)</b>", table_cell_style),
            Paragraph("<b>-0.0025 (-0.25%)</b>", table_cell_style),
            Paragraph("<b>+0.0047 (+0.47%)</b>", table_cell_style),
            Paragraph("During Ramadan flag months, prices slightly cooled on average due to market interventions; non-Ramadan months experienced general inflation drift.", table_cell_style)
        ],
        [
            Paragraph("<b>Standard Deviation (<i>σ</i>)</b>", table_cell_style),
            Paragraph("<b>0.0450 (4.50%)</b>", table_cell_style),
            Paragraph("<b>0.0400 (4.00%)</b>", table_cell_style),
            Paragraph("Ramadan months exhibit higher price volatility (4.50% vs 4.00%) due to erratic festive demand and speculative hoarding.", table_cell_style)
        ],
    ]
    dt = Table(dataset_table_data, colWidths=[90, 95, 95, 224])
    dt.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#2B6CB0")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
        ('PADDING', (0, 0), (-1, -1), 3.5),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(dt)
    story.append(Spacer(1, 6))

    # ---------------------------------------------------------
    # SECTION 6: SAMPLE VARIANCE & BESSEL'S CORRECTION
    # ---------------------------------------------------------
    story.append(Paragraph("6. Sample Variance and Bessel's Correction (<font face='Courier'><b>ddof=1</b></font>)", h1_style))
    story.append(make_code_box(
        "# sample variances\n"
        "s1_sq, s2_sq = np.var(data1, ddof=1), np.var(data2, ddof=1)\n"
        "#delta degree of freedom is 1 because it is sample"
    ))
    story.append(Spacer(1, 2))
    story.append(Paragraph(
        "<b>Why is <font face='Courier'><b>ddof=1</b></font> mandatory when calculating sample variance?</b><br/>"
        "In NumPy, <font face='Courier'><b>np.var()</b></font> by default computes the population variance by dividing by <i>N</i>:",
        body_style
    ))
    story.append(make_display_equation('pop_var', width=140, height=26, caption="Biased Population Variance Formula (Default in NumPy)"))
    story.append(Paragraph(
        "However, when you only have a <i>sample</i> rather than the entire population, using the sample mean <i>x̄</i> causes a mathematical issue called <b>downward bias</b>.",
        body_style
    ))
    story.append(Paragraph(
        "Because the sample mean is calculated from the sample itself, the data points will naturally be closer to <i>x̄</i> than they are to the true, unknown population mean <i>μ</i>. "
        "Dividing by <i>N</i> consistently underestimates the true real-world spread.",
        body_style
    ))
    story.append(Paragraph(
        "<b>Bessel's Correction (<font face='Courier'><b>ddof=1</b></font>):</b> By setting <font face='Courier'><b>ddof=1</b></font> (Delta Degrees of Freedom = 1), NumPy divides by <b><i>n - 1</i></b> instead of <i>n</i>:",
        body_style
    ))
    story.append(make_display_equation('sample_var', width=170, height=26, caption="Unbiased Sample Variance Formula (Bessel's Correction)"))
    story.append(Paragraph(
        "Dividing by the slightly smaller denominator (<i>n</i> - 1) slightly expands the result, exactly canceling the bias and producing an <b>unbiased estimator</b> of true population variance.",
        body_style
    ))
    story.append(Spacer(1, 6))

    # ---------------------------------------------------------
    # SECTION 7: 95% CONFIDENCE INTERVAL
    # ---------------------------------------------------------
    story.append(Paragraph("7. The 95% Confidence Interval for Difference of Means", h1_style))
    story.append(make_code_box(
        "# 95% confidence interval\n"
        "ci = stats.t.interval(0.95, df, loc=mean_diff, scale=std_err)"
    ))
    story.append(Spacer(1, 2))
    story.append(Paragraph(
        "<b>Deconstructing the Parameters of <font face='Courier'><b>stats.t.interval</b></font>:</b>",
        body_style
    ))
    story.append(Paragraph(
        "• <b><font face='Courier'><b>0.95</b></font>:</b> Specifies the 95% confidence level. We want the boundaries that contain the true population parameter in 95 out of 100 repetitions.",
        bullet_style
    ))
    story.append(Paragraph(
        "• <b><font face='Courier'><b>df = n1 + n2 - 2</b></font>:</b> Degrees of freedom for two pooled samples (84 + 868 - 2 = 950). It specifies the exact shape of the Student's t-distribution curve (fatter tails than Normal for smaller samples).",
        bullet_style
    ))
    story.append(Paragraph(
        "• <b><font face='Courier'><b>loc = mean_diff</b></font>:</b> The center point of the interval (the observed difference in means: <i>x̄</i><sub>1</sub> - <i>x̄</i><sub>2</sub>).",
        bullet_style
    ))
    story.append(Paragraph(
        "• <b><font face='Courier'><b>scale = std_err</b></font>:</b> The standard error of the difference, computed via pooled variance:",
        bullet_style
    ))
    story.append(make_display_equation('pooled_var', width=210, height=28, caption="Pooled Variance Formula (Assuming Equal Variances)"))
    story.append(make_display_equation('std_err', width=150, height=28, caption="Standard Error of the Difference"))
    story.append(make_display_equation('ci_formula', width=210, height=24, caption="Confidence Interval Equation"))

    t_img = OUTPUTS_DIR / "two_sample_t_test.png"
    if t_img.exists():
        story.append(Spacer(1, 2))
        story.append(Image(str(t_img), width=180, height=110))
        story.append(Paragraph("Figure 3: Two-sample t-test visualization with sample variance error bars (<font face='Courier'>fmt='k_', capsize=5</font>).", caption_style))

    story.append(make_callout_box(
        "How to Interpret the Result [-0.0155, 0.0011] Like a Data Scientist",
        "The test calculated a 95% CI of <b>[-0.0155, +0.0011]</b>. "
        "Notice that this interval spans from a negative number (-1.55%) to a positive number (+0.11%) and <b>straddles zero (0.00)</b>! "
        "Because zero is inside the 95% confidence interval, <i>zero difference is a plausible true value</i>. "
        "This immediately tells us—without even looking at the p-value—that we <b>Fail to Reject the Null Hypothesis</b>: the average Ramadan price return is not significantly different from non-Ramadan months at <i>α</i> = 0.05."
    ))
    story.append(Spacer(1, 6))

    # ---------------------------------------------------------
    # SECTION 8: MASTER SUMMARY TABLE OF FORMULAS
    # ---------------------------------------------------------
    story.append(Paragraph("8. Master Reference of Code Functions &amp; Mathematical Formulas", h1_style))
    summary_data = [
        [
            Paragraph("<b>Concept / Task</b>", table_header_style),
            Paragraph("<b>Python Code</b>", table_header_style),
            Paragraph("<b>Mathematical Formula</b>", table_header_style),
            Paragraph("<b>Interpretation / Decision Rule</b>", table_header_style)
        ],
        [
            Paragraph("<b>Pre-Ramadan Baseline</b>", table_cell_style),
            Paragraph("<font face='Courier'><b>(P_m1 + P_m2) / 2</b></font>", table_cell_style),
            Paragraph("<i>P</i><sub>base</sub> = (<i>P</i><sub><i>m</i>-1</sub> + <i>P</i><sub><i>m</i>-2</sub>)/2", table_cell_style),
            Paragraph("Controls for background price inflation prior to Ramadan.", table_cell_style)
        ],
        [
            Paragraph("<b>Ramadan Surge Metric</b>", table_cell_style),
            Paragraph("<font face='Courier'><b>(P_flag - P_base)/P_base</b></font>", table_cell_style),
            Paragraph("Surge = (<i>P</i><sub>flag</sub> - <i>P</i><sub>base</sub>) / <i>P</i><sub>base</sub>", table_cell_style),
            Paragraph("Fractional change during Ramadan festival month.", table_cell_style)
        ],
        [
            Paragraph("<b>Eigen-System</b>", table_cell_style),
            Paragraph("<font face='Courier'><b>np.linalg.eig(A)</b></font>", table_cell_style),
            Paragraph("<b>A · v = λ · v</b>", table_cell_style),
            Paragraph("<i>λ</i> &gt; 0 confirms positive-definiteness and system stability.", table_cell_style)
        ],
        [
            Paragraph("<b>One-Sample t-Test</b>", table_cell_style),
            Paragraph("<font face='Courier'><b>stats.ttest_1samp(data, 0)</b></font>", table_cell_style),
            Paragraph("<i>t</i> = (<i>x̄</i> - <i>μ</i><sub>0</sub>) / (<i>s</i> / √<i>n</i>)", table_cell_style),
            Paragraph("If <i>p</i> &lt; 0.05, reject <i>H</i><sub>0</sub> (surge is significantly non-zero).", table_cell_style)
        ],
        [
            Paragraph("<b>Pooled Variance</b>", table_cell_style),
            Paragraph("<font face='Courier'><b>sp_sq = (...) / (n1+n2-2)</b></font>", table_cell_style),
            Paragraph("<i>s</i><sub>p</sub><sup>2</sup> = [(<i>n</i><sub>1</sub>-1)<i>s</i><sub>1</sub><sup>2</sup> + (<i>n</i><sub>2</sub>-1)<i>s</i><sub>2</sub><sup>2</sup>] / (<i>n</i><sub>1</sub>+<i>n</i><sub>2</sub>-2)", table_cell_style),
            Paragraph("Weighted average variance assuming equal population variances.", table_cell_style)
        ],
        [
            Paragraph("<b>Chi-Square Fit</b>", table_cell_style),
            Paragraph("<font face='Courier'><b>np.sum((O - E)**2 / E)</b></font>", table_cell_style),
            Paragraph("<i>χ</i><sup>2</sup> = Σ [(<i>O</i><sub>i</sub> - <i>E</i><sub>i</sub>)<sup>2</sup> / <i>E</i><sub>i</sub>]", table_cell_style),
            Paragraph("If <i>χ</i><sup>2</sup> &gt; critical value, reject distribution fit.", table_cell_style)
        ],
        [
            Paragraph("<b>Monte Carlo Risk</b>", table_cell_style),
            Paragraph("<font face='Courier'><b>np.mean(sim &gt; 0.10)</b></font>", table_cell_style),
            Paragraph("<i>P̂</i> = (1 / <i>N</i>) Σ <b>I</b>(<i>x</i><sub>i</sub> &gt; 0.10)", table_cell_style),
            Paragraph("Approaches analytical probability as <i>N</i> &rarr; &infin; (Law of Large Numbers).", table_cell_style)
        ],
    ]
    st = Table(summary_data, colWidths=[85, 135, 140, 144])
    st.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1A365D")),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E0")),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor("#F7FAFC")]),
        ('PADDING', (0, 0), (-1, -1), 3.5),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    story.append(st)

    # Build document
    doc.build(story, canvasmaker=NumberedCanvas)
    print(f"Successfully generated clean PDF: {filename}")

if __name__ == "__main__":
    build_pdf()

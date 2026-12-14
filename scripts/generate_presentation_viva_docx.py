#!/usr/bin/env python3
"""
================================================================================
CSE 413: Simulation and Modeling - Final Project
Presentation and Viva Defense Scripts (Bangla & Academic English)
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
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

# Setup paths based on script location
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
DOCS_DIR = PROJECT_ROOT / "docs"
DOCS_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_DOCX = DOCS_DIR / "CSE413_Presentation_and_Viva_Scripts_Bangla.docx"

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
    left.set(qn("w:sz"), "24") # 3pt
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

    r3 = p_title.add_run("Complete Presentation Speeches & Viva Defense Scripts (Part-by-Part in Academic Bangla)\n")
    r3.font.name = "Times New Roman"
    r3.font.size = Pt(11)
    r3.font.italic = True
    r3.font.color.rgb = RGBColor(0, 0, 0)

    # Metadata Table
    meta_headers = ["Project Attribute", "Academic Detail"]
    meta_rows = [
        ["Course Title", "Simulation and Modeling (CSE 413)"],
        ["Academic Level / Term", "Level 4, Term 1 (4/1) | Credit Hour: 3.0"],
        ["Course Teacher", "Audity Ghosh, Lecturer, Department of CSE, UITS"],
        ["Student Name & ID", "Kazi Md. Azhar Uddin Abeer (4xrhd) | Dept. of CSE, UITS"],
        ["Primary Dataset", "United Nations World Food Programme (WFP) Market Prices (2006 to 2026)"],
        ["Key Target Staples", "Coarse Rice, Masur Lentils, Palm Oil, Wheat Flour (Atta)"],
        ["Market Jurisdictions", "Dhaka Division (Urban Consumer) & National Average (Producer Weighted)"],
        ["Analytical Core", "NumPy Vectors, Matrix Operations, t-Tests, Chi-Square GOF, Monte Carlo, 3D Trajectory"]
    ]
    build_table(doc, meta_headers, meta_rows)

    # =========================================================================
    # SECTION 1: PRESENTATION OPENING & PROJECT OVERVIEW
    # =========================================================================
    add_custom_heading(doc, "Section 1: Presentation Opening & Project Overview (প্রেজেন্টেশন সূচনা)", level=1)
    
    add_body_paragraph(doc, 
        "প্রেজেন্টেশন শুরু করার সময় পরীক্ষক এবং ক্লাসরুমের উদ্দেশ্যে স্পষ্ট কণ্ঠে প্রাথমিক পরিচিতি, গবেষণার সমস্যা এবং গবেষণালব্ধ ডেটার পটভূমি তুলে ধরতে হবে।",
        bold_prefix="মূল উপস্থাপনা কৌশল: "
    )

    add_callout(doc, [
        "স্লাইড শিরোনাম: Simulation and Modeling of Ramadan Food Price Surges in Bangladesh (2006 to 2026)",
        "১. গবেষণার পটভূমি: প্রতি বছর রমজান মাসের পূর্বে নিত্যপ্রয়োজনীয় পণ্যের বাজারে অস্বাভাবিক মূল্যবৃদ্ধি নিয়ে ব্যাপক গণমাধ্যম বিতর্ক ও জনসচেতনতা তৈরি হয়।",
        "২. মূল প্রশ্ন: রমজানের এই মূল্যবৃদ্ধি কি পরিসংখ্যানগতভাবে তাৎপর্যপূর্ণ (Statistically Significant) নাকি এটি সাধারণ ঋতুভিত্তিক স্বাভাবিক তারতম্য?",
        "৩. ডেটাসেট পরিচিতি: জাতিসংঘের বিশ্ব খাদ্য কর্মসূচি (WFP) এর ২০০৬ থেকে ২০২৬ সাল পর্যন্ত দীর্ঘ ২০ বছরের নির্ভরযোগ্য মাসিক বাজার দর ডেটাসেট।",
        "৪. ৪টি প্রধান পণ্য: মোটা চাল (Coarse Rice), মসুর ডাল (Masur Lentils), পাম তেল (Palm Oil), এবং আটা (Wheat Flour)।",
        "৫. দুটি স্বতন্ত্র বাজার সিরিজ: ঢাকা ডিভিশন (মেগা-কনজিউমার মার্কেট) এবং ন্যাশনাল এভারেজ (প্রডিউসার-ব্যালেন্সড মার্কেট)।"
    ], title="স্লাইড ১: মূল বুলেট পয়েন্টসমূহ (Slide Outline)", is_viva=False)

    add_callout(doc, [
        "\"আসসালামু আলাইকুম সম্মানিত শিক্ষক এবং সহপাঠীবৃন্দ। আমাদের ফাইনাল প্রজেক্টে সবাইকে স্বাগতম। আমাদের প্রজেক্টের শিরোনাম হচ্ছে: 'Simulation and Modeling of Ramadan Price Surges in Bangladesh Staples'.\"",
        "",
        "\"বাংলাদেশে প্রতি বছর রমজান মাস আসার পূর্বে বাজারে চাল, ডাল, তেল এবং আটার মতো নিত্যপ্রয়োজনীয় খাদ্যপণ্যের দাম হঠাৎ বৃদ্ধি পাওয়া নিয়ে ব্যাপক জনআলোচনা সৃষ্টি হয়। আমাদের প্রজেক্টের মূল উদ্দেশ্য ছিল: অনুমানের ওপর নির্ভর না করে সিমুলেশন অ্যান্ড মডেলিংয়ের বৈজ্ঞানিক ফ্রেমওয়ার্কে বাস্তব ডেটার মাধ্যমে যাচাই করা যে, রমজান উপলক্ষে মূল্যবৃদ্ধির এই প্রবণতা আসলেই পরিসংখ্যানগতভাবে কতটা তাৎপর্যপূর্ণ।\"",
        "",
        "\"এ জন্য আমরা জাতিসংঘের ওয়ার্ল্ড ফুড প্রোগ্রাম (WFP) এর ২০০৬ থেকে ২০২৬ সাল পর্যন্ত দীর্ঘ ২০ বছরের ২০৪টি মাসের বাজার দর সংগ্রহ করেছি। হিজরি ক্যালেন্ডার চান্দ্র বর্ষপঞ্জি হওয়ায় রমজান মাস প্রতি বছর গ্রেগরিয়ান ক্যালেন্ডারে প্রায় ১১ দিন এগিয়ে আসে। আমরা ক্যালেন্ডার ড্রিফট মডেল তৈরি করে প্রতিটি রমজানের ফ্ল্যাগ মাস এবং তার পূর্ববর্তী দুই মাসের বেসলাইন মূল্যের সাথে তুলনা করে প্রকৃত রমজান সার্জ (Surge) পরিমাপ করেছি।\"",
        "",
        "\"আমাদের সম্পূর্ণ কাজটি ল্যাব ডে ১ থেকে ল্যাব ডে ৮ পর্যন্ত মোট ৮টি অংশে বিভক্ত, যার মধ্যে রয়েছে ভেক্টর অ্যানালাইসিস, ৪x৪ লিনিয়ার অ্যালজেব্রা ম্যাট্রিক্স অপারেশন, হাইপোথিসিস টেস্টিং, কাই-স্কয়ার গুডনেস-অব-ফিট টেস্ট, মন্টে কার্লো রিস্ক সিমুলেশন এবং ৩ডি ডাইনামিক ফেজ ট্র্যাজেক্টরি অ্যানিমেশন।\""
    ], title="মুখে বলার স্ক্রিপ্ট (Verbatim Presentation Speech in Bangla)", is_viva=False)

    add_custom_heading(doc, "প্রত্যাশিত ভাইভা প্রশ্নোত্তর: প্রজেক্ট ওভারভিউ ও ডেটাসেট", level=2)

    add_callout(doc, [
        "প্রশ্ন ১: আপনি এই প্রজেক্টের জন্য রমজানের মূল্যবৃদ্ধি কেন বেছে নিলেন এবং এর বাস্তব গুরুত্ব কী?",
        "উত্তর: খাদ্যপণ্যের মূল্যবৃদ্ধি উন্নয়নশীল দেশের খাদ্য নিরাপত্তা এবং সাধারণ মানুষের জীবনযাত্রার ব্যয়ের সাথে সরাসরি জড়িত। পলিসি মেকাররা প্রায়ই বুঝতে পারেন না কোন পণ্যে রমজানের পূর্বে জরুরি ওপেন মার্কেট সেল (OMS) বা ভর্তুকি দেওয়া প্রয়োজন। সিমুলেশন মডেলের মাধ্যমে আমরা দেখতে চেয়েছি কোন পণ্যগুলোতে বাস্তব ঝুঁকি রয়েছে এবং কোনগুলোতে বাজার স্বাভাবিক থাকে, যাতে সরকার পূর্বানুমানমূলক পদক্ষেপ নিতে পারে।",
        "",
        "প্রশ্ন ২: রমজান সার্জ (Surge) হিসেব করার গাণিতিক সূত্রটি কী?",
        "উত্তর: সার্জ হিসেব করার সূত্রটি হলো:",
        "Surge = [P(flag_month) / mean(P(baseline_m1), P(baseline_m2))] - 1",
        "এখানে P(flag_month) হলো রমজানের সিংহভাগ দিন ধারণকারী মাসের খাদ্যমূল্য। আর baseline_m1 ও baseline_m2 হলো রমজান শুরুর পূর্ববর্তী দুই ক্যালেন্ডার মাসের খাদ্যমূল্য। এদের গড় দিয়ে ভাগ করে ১ বিয়োগ করলে আনুপাতিক মূল্যবৃদ্ধি বা হ্রাস নির্ণয় করা যায়।",
        "",
        "প্রশ্ন ৩: ঢাকা বিভাগ এবং জাতীয় বাজার আলাদাভাবে কেন বিশ্লেষণ করলেন?",
        "উত্তর: ঢাকা হলো সম্পূর্ণ আমদানিনির্ভর ও ভোগকারী মেগা-সিটি, যেখানে নিজস্ব কোনো কৃষি উৎপাদন নেই। ফলে মধ্যস্বত্বভোগী ও সরবরাহ ঘাটতির প্রভাব ঢাকায় দ্রুত পড়ে। অন্যদিকে জাতীয় সিরিজ দেশের সকল জেলা ও উৎপাদন অঞ্চলের সমন্বিত চিত্র প্রকাশ করে। দুটি সিরিজ পাশাপাশি তুলনার মাধ্যমে স্থানীয় বনাম জাতীয় বাজার গতিপ্রকৃতি স্পষ্টভাবে বোঝা যায়।"
    ], title="ভাইভা ডিফেন্স: ওভারভিউ ও ডেটা কাঠামো", is_viva=True)

    # =========================================================================
    # SECTION 2: PART 1 - SCALAR AND VECTOR MATHEMATICAL ANALYSIS
    # =========================================================================
    add_custom_heading(doc, "Section 2: Part 1 - Scalar and Vector Mathematical Analysis (পার্ট ১: ভেক্টর ও স্কেলার বিশ্লেষণ)", level=1)
    
    add_body_paragraph(doc, 
        "ল্যাব ডে ১ এর নির্দেশনা অনুযায়ী ২০ বছরের জাতীয় পর্যায়ের মোটা চালের রমজান সার্জ ভেক্টরে পাইথনের NumPy লাইব্রেরির কোর ভেক্টর ও গাণিতিক অপারেশন বাস্তবায়ন করা হয়েছে।",
        bold_prefix="পার্ট ১ এর সারসংক্ষেপ: "
    )

    add_callout(doc, [
        "স্লাইড শিরোনাম: Part 1 - Vector & Scalar Mathematical Operations (Lab Day 1)",
        "১. লক্ষ্য: মোটা চালের ২০ বছরের রমজান সার্জ ভেক্টরের ওপর পরিসংখ্যানগত ও স্কেলার অপারেশন পরিচালনা।",
        "২. মৌলিক ভেক্টর মেট্রিক্স:",
        "   - ভেক্টরের আকার (len): ২০টি উপাদান (২০০৬ থেকে ২০২৬ সাল)।",
        "   - সর্বোচ্চ সার্জ (np.max): +১১.৬৮% (২০০৯ সালে, সূচক ৩)।",
        "   - সর্বনিম্ন সার্জ (np.min): -৬.১০% (২০০৮ সালে, সূচক ২)।",
        "   - গড় বৃদ্ধি (np.mean): +১.০৭% | মিডিয়ান বৃদ্ধি (np.median): +০.০০%",
        "   - স্যাম্পল স্ট্যান্ডার্ড ডেভিয়েশন (np.std, ddof=1): ৭.১২%",
        "   - মোট উপাদানের যোগফল (np.sum): ০.২১৩৮",
        "৩. স্কেলার ফাংশনসমূহ: np.sin, np.cos, np.tan, np.exp, np.abs, np.sqrt, np.round, np.floor, np.ceil, np.log।"
    ], title="স্লাইড ২: পার্ট ১ স্লাইড আউটলাইন", is_viva=False)

    add_callout(doc, [
        "\"সম্মানিত শিক্ষকবৃন্দ, পার্ট ১-এ আমরা সিমুলেশন অ্যান্ড মডেলিং ল্যাব ডে ১ এর পাঠ্যক্রম অনুসারে ভেক্টর এবং স্কেলার গাণিতিক বিশ্লেষণ সম্পন্ন করেছি।\"",
        "",
        "\"আমরা জাতীয় পর্যায়ের মোটা চালের ২০ বছরের রমজান সার্জ ভেক্টর নিয়েছি। এই ভেক্টরে NumPy এর কোর ভেক্টর ফাংশনগুলো প্রয়োগ করার পর আমরা পাই: ভেক্টরটির মোট দৈর্ঘ্য ২০। চালের সর্বোচ্চ রমজান সার্জ ছিল ১১.৬৮%, যা ২০০৯ সালে ইনডেক্স ৩ এ সংঘটিত হয়। সর্বনিম্ন সার্জ ছিল -৬.১০%, যা ২০০৮ সালের বৈশ্বিক খাদ্য সংকটের সময় ইনডেক্স ২ এ ঘটে।\"",
        "",
        "\"আমাদের বিশ্লেষণের গুরুত্বপূর্ণ ফলাফল হলো, ২০ বছরে জাতীয় পর্যায়ে চালের গড় রমজান মূল্যবৃদ্ধি ছিল মাত্র ১.০৭%, এবং এর মিডিয়ান প্রায় শূন্যের কোঠায়। কিন্তু এর স্যাম্পল স্ট্যান্ডার্ড ডেভিয়েশন এসেছে ৭.১২%। স্ট্যান্ডার্ড ডেভিয়েশন গড়ের চেয়ে প্রায় ৭ গুণ বড় হওয়ায় এটি প্রমাণ করে যে চালের মূল্যে বছরভেদে ব্যাপক অস্থিরতা (Volatility) বিদ্যমান।\"",
        "",
        "\"এছাড়াও আমরা ল্যাবের প্রয়োজনীয় এলিমেন্ট-ওয়াইজ ম্যাথমেটিক্যাল ফাংশন যেমন সাইন, কোসাইন, এক্সপোনেনশিয়াল, রাউন্ড এবং লগারিদম সফলভাবে প্রদর্শন করেছি।\""
    ], title="মুখে বলার স্ক্রিপ্ট (Part 1 Presentation Speech in Bangla)", is_viva=False)

    add_custom_heading(doc, "প্রত্যাশিত ভাইভা প্রশ্নোত্তর: পার্ট ১ ভেক্টর অপারেশন", level=2)

    add_callout(doc, [
        "প্রশ্ন ১: স্যাম্পল স্ট্যান্ডার্ড ডেভিয়েশন বের করার সময় আপনি np.std(ddof=1) কেন ব্যবহার করেছেন?",
        "উত্তর: অত্যন্ত গুরুত্বপূর্ণ প্রশ্ন স্যার। পপুলেশন স্ট্যান্ডার্ড ডেভিয়েশন হিসেব করার সময় মোট সংখ্যা N দিয়ে ভাগ করা হয়। কিন্তু যখন আমরা সমগ্র পপুলেশনের পরিবর্তে একটি স্যাম্পল নিয়ে কাজ করি, তখন স্যাম্পল গড় (x_bar) হিসেব করার জন্য ১ ডিগ্রি অব ফ্রিডম ব্যয় হয়ে যায়। পপুলেশন ভ্যারিয়েন্সের নিরপেক্ষ প্রাক্কলন (Unbiased Estimator) পেতে বেসেলের সংশোধন (Bessel's Correction) অনুযায়ী হর-এ N এর পরিবর্তে N - 1 দিয়ে ভাগ করতে হয়। NumPy-তে ডিফল্ট ddof=0 থাকে, তাই স্যাম্পল ফর্মুলা নিশ্চিত করতে আমরা ddof=1 (Delta Degrees of Freedom = 1) ব্যবহার করেছি।",
        "",
        "প্রশ্ন ২: np.max() এবং np.argmax() এর মধ্যে পার্থক্য কী?",
        "উত্তর: np.max() ভেক্টরের মধ্যকার সর্বোচ্চ সাংখ্যিক মান সরাসরি রিটার্ন করে (যেমন চালের ক্ষেত্রে ০.১১৬৮ বা ১১.৬৮%)। আর np.argmax() ওই সর্বোচ্চ মানটি অ্যারের কত নম্বর ইনডেক্সে বা পজিশনে রয়েছে সেই ইনডেক্স নম্বর রিটার্ন করে (যেমন ইনডেক্স ৩)।",
        "",
        "প্রশ্ন ৩: লগারিদম ফাংশন np.log() মূল্যের ক্ষেত্রে কেন প্রয়োজন হয়?",
        "উত্তর: অর্থনীতি ও সিমুলেশনে সাধারণ শতকরা পরিবর্তনের চেয়ে লগ রিটার্ন (Log Returns) বেশি কার্যকর। কারণ লগ রিটার্ন সময়কাল জুড়ে অ্যাডিটিভ (Time-additive), প্রতিসম (Symmetric) এবং এটি স্ট্যাটিস্টিক্যাল নরমালিটি বজায় রাখতে সহায়তা করে।"
    ], title="ভাইভা ডিফেন্স: পার্ট ১ গাণিতিক বিশ্লেষণ", is_viva=True)

    # =========================================================================
    # SECTION 3: PART 2 - MULTI-COMMODITY MATRIX OPERATIONS & LINEAR ALGEBRA
    # =========================================================================
    add_custom_heading(doc, "Section 3: Part 2 - Multi-Commodity Matrix Operations & Linear Algebra (পার্ট ২: লিনিয়ার অ্যালজেব্রা)", level=1)
    
    add_body_paragraph(doc, 
        "ল্যাব ডে ২ এর আওতায় ৪টি নিত্যপ্রয়োজনীয় পণ্যের ঢাকা ও জাতীয় বাজার রিটার্ন নিয়ে দুটি ৪x৪ কোরিলেশন ম্যাট্রিক্স A ও B গঠন করে তাদের ডিটারমিন্যান্ট, র্যাংক, ইনভার্স, আইগেনভ্যালু এবং অ্যারিথমেটিক অপারেশন বিশ্লেষণ করা হয়েছে।",
        bold_prefix="পার্ট ২ এর সারসংক্ষেপ: "
    )

    add_callout(doc, [
        "স্লাইড শিরোনাম: Part 2 - Matrix Operations & Linear Algebra (Lab Day 2)",
        "১. লক্ষ্য: ৪টি প্রধান খাদ্যপণ্যের মাসিক মূল্যের পরিবর্তনশীলতা এবং কোরিলেশন ম্যাট্রিক্স গঠন।",
        "২. ম্যাট্রিক্স কাঠামো: Matrix A (ঢাকা বাজার) এবং Matrix B (জাতীয় বাজার), আকার ৪x৪।",
        "৩. লিনিয়ার অ্যালজেব্রা মেট্রিক্স:",
        "   - ডিটারমিন্যান্ট: det(A) = 0.7655 > 0, det(B) = 0.7535 > 0 (নন-সিঙ্গুলার ম্যাট্রিক্স)।",
        "   - ম্যাট্রিক্স র্যাংক: উভয় ম্যাট্রিক্সের Rank = 4 (ফুল র্যাংক, কোনো লিনিয়ার ডিপেনডেন্সি নেই)।",
        "   - ম্যাট্রিক্স ইনভার্স: যেহেতু det != 0, তাই ইনভার্স A^-1 এবং B^-1 সুসংজ্ঞায়িত ও বিদ্যমান।",
        "   - ক্যারেক্টারিস্টিক সমীকরণ ও আইগেনভ্যালু: np.poly(A) এবং np.linalg.eig(A)। সকল আইগেনভ্যালু কঠোরভাবে ধনাত্মক, যা পজিটিভ ডেফিনিট ম্যাট্রিক্স প্রমাণ করে।",
        "৪. ম্যাট্রিক্স পাটিগণিত: ম্যাট্রিক্স যোগ (A + B), বিয়োগ (A - B), এবং ডট প্রোডাক্ট (A · B)।",
        "৫. ভিজ্যুয়ালাইজেশন: ফ্ল্যাটেন্ড সিকোয়েন্স লাইন গ্রাফ, স্ক্যাটার প্লট, সি-বোর্ন হিটম্যাপ এবং ৩-প্যানেল সাবপ্লট বার চার্ট।"
    ], title="স্লাইড ৩: পার্ট ২ স্লাইড আউটলাইন", is_viva=False)

    add_callout(doc, [
        "\"পার্ট ২-এ আমরা ল্যাব ডে ২ এর সিলেবাস অনুযায়ী লিনিয়ার অ্যালজেব্রা এবং ম্যাট্রিক্স অপারেশন পরিচালনা করেছি।\"",
        "",
        "\"আমরা চারটি পণ্যের মাসিক মূল্য পরিবর্তন থেকে দুটি ৪x৪ কোরিলেশন ম্যাট্রিক্স গঠন করেছি: ঢাকা বাজারের জন্য ম্যাট্রিক্স A এবং জাতীয় বাজারের জন্য ম্যাট্রিক্স B। লিনিয়ার অ্যালজেব্রা বিশ্লেষণে আমরা দেখতে পাই: ম্যাট্রিক্স A এর ডিটারমিন্যান্ট ০.৭৬৫৫ এবং ম্যাট্রিক্স B এর ডিটারমিন্যান্ট ০.৭৫৩৫। উভয় ম্যাট্রিক্সেরই র্যাংক ৪, অর্থাৎ এটি একটি ফুল-র্যাংক সিস্টেম।\"",
        "",
        "\"যেহেতু ডিটারমিন্যান্ট শূন্য নয়, তাই ম্যাট্রিক্স দুটি নন-সিঙ্গুলার এবং এদের ইনভার্স বিদ্যমান। আমরা np.poly ব্যবহার করে ক্যারেক্টারিস্টিক পলিনোমিয়ালের সহগ বের করেছি এবং np.linalg.eig দিয়ে আইগেনভ্যালু হিসেব করেছি। ম্যাট্রিক্সের সকল আইগেনভ্যালু কঠোরভাবে ধনাত্মক এসেছে, যা প্রমাণ করে পণ্যের বাজার সহ-মুভমেন্ট ধনাত্মক নির্দিষ্ট (Positive Definite) এবং কোনো মাল্টিকলিনিয়ারিটি সমস্যা নেই।\"",
        "",
        "\"সবশেষে আমরা ম্যাট্রিক্স যোগ, বিয়োগ এবং ডট প্রোডাক্ট সম্পন্ন করেছি এবং সেগুলোর ফ্ল্যাটেন্ড সিকোয়েন্স, স্ক্যাটার প্লট, সি-বোর্ন কোরিলেশন হিটম্যাপ এবং ৩-প্যানেল সাবপ্লট গ্রাফ তৈরি করেছি।\""
    ], title="মুখে বলার স্ক্রিপ্ট (Part 2 Presentation Speech in Bangla)", is_viva=False)

    add_custom_heading(doc, "প্রত্যাশিত ভাইভা প্রশ্নোত্তর: পার্ট ২ ম্যাট্রিক্স অপারেশন", level=2)

    add_callout(doc, [
        "প্রশ্ন ১: কোরিলেশন ম্যাট্রিক্সের ডিটারমিন্যান্ট ০.৭৬৫৫ আসার তাৎপর্য কী?",
        "উত্তর: কোনো ম্যাট্রিক্সের ডিটারমিন্যান্ট যদি শূন্য হতো, তবে ম্যাট্রিক্সটি সিঙ্গুলার হতো এবং এর অর্থ দাঁড়াতো যে এক পণ্যের দাম পরিবর্তন অন্য পণ্যের দাম পরিবর্তনের সম্পূর্ণ লিনিয়ার কম্বিনেশন (Perfect Multicollinearity)। ডিটারমিন্যান্ট ০.৭৬৫৫ এবং ফুল র্যাংক (৪) প্রমাণ করে যে ৪টি পণ্য বাজারে স্বতন্ত্র অর্থনৈতিক আচরণ প্রকাশ করে এবং তাদের মধ্যে কোনো অপ্রয়োজনীয় বা পুনরাবৃত্তিমূলক চলক নেই।",
        "",
        "প্রশ্ন ২: ক্যারেক্টারিস্টিক সমীকরণ (Characteristic Equation) কী এবং আইগেনভ্যালু কীভাবে বের করেছেন?",
        "উত্তর: ক্যারেক্টারিস্টিক সমীকরণ হলো det(A - lambda * I) = 0, যেখানে A হলো প্রদত্ত ম্যাট্রিক্স, lambda হলো আইগেনভ্যালু এবং I হলো আইডেন্টিটি ম্যাট্রিক্স। পাইথনে আমরা np.poly(A) ব্যবহার করে ৪-ডিগ্রি পলিনোমিয়ালের সহগগুলো নির্ণয় করেছি এবং np.roots() অথবা np.linalg.eig(A) দিয়ে ৪টি আইগেনভ্যালু বের করেছি।",
        "",
        "প্রশ্ন ৩: ম্যাট্রিক্স A - B (ঢাকা বিয়োগ জাতীয়) থেকে বাস্তব কী সিদ্ধান্তে পৌঁছানো যায়?",
        "উত্তর: ম্যাট্রিক্স A - B বিশ্লেষণ করে দেখা যায় যে ভোজ্যতেল এবং চালের মধ্যে সহ-সম্পর্ক ঢাকায় জাতীয় গড়ের চেয়ে বেশি শক্তিশালী। এর কারণ ঢাকায় খাদ্য সরবরাহ চেইনে সিন্ডিকেট বা একক পাইকারি বাজার (যেমন বাদামতলী বা মৌলভীবাজার) থেকে রিটেল পর্যায়ে দাম দ্রুত ছড়িয়ে পড়ে।"
    ], title="ভাইভা ডিফেন্স: পার্ট ২ লিনিয়ার অ্যালজেব্রা", is_viva=True)

    # =========================================================================
    # SECTION 4: PART 3 - PROBABILITY DISTRIBUTIONS & RANDOM NUMBERS
    # =========================================================================
    add_custom_heading(doc, "Section 4: Part 3 - Probability Distributions & Random Variates (পার্ট ৩: সম্ভাব্যতা বিন্যাস)", level=1)
    
    add_body_paragraph(doc, 
        "ল্যাব ডে ৩ এর ফ্রেমওয়ার্ক মেনে ইউনিফর্ম ও নরমাল ডিস্ট্রিবিউশন মডেলিং, প্রবাবিলিটি ডেনসিটি ফাংশন এবং ফিক্সড সীডের সাহায্যে সিমুলেশনের পুনরাবৃত্তির নিশ্চয়তা প্রদর্শন করা হয়েছে।",
        bold_prefix="পার্ট ৩ এর সারসংক্ষেপ: "
    )

    add_callout(doc, [
        "স্লাইড শিরোনাম: Part 3 - Probability Distributions & Random Sampling (Lab Day 3)",
        "১. লক্ষ্য: স্টোকাস্টিক সিমুলেশনে দৈব চলকের আচরণ এবং সম্ভাব্যতা বিন্যাস মডেলিং।",
        "২. ইউনিফর্ম বিন্যাস (Uniform Distribution): একটি নির্দিষ্ট সীমা [a, b] এর মধ্যে প্রতিটি মানের ঘটার সম্ভাবনা সম্পূর্ণ সমান (Flat density, f(x) = 1/(b - a))।",
        "৩. নরমাল বিন্যাস (Normal / Gaussian Distribution): বেল-আকৃতির কার্ভ যেখানে মানসমূহ কেন্দ্রীয় গড়ের কাছাকাছি ক্লাস্টার করে এবং চরম মান ক্রমশ বিরল হয়ে যায়।",
        "৪. র্যান্ডম সীড ও পুনরাবৃত্তি (Random Seed): np.random.seed(42) ব্যবহারের মাধ্যমে সিউডো-র্যান্ডম জেনারেটরের প্রারম্ভিক অবস্থা স্থির রাখা হয়েছে, যাতে যে কোনো প্ল্যাটফর্মে সিমুলেশনের ফলাফল ১০০% হুবহু পুনরুৎপাদন করা যায়।"
    ], title="স্লাইড ৪: পার্ট ৩ স্লাইড আউটলাইন", is_viva=False)

    add_callout(doc, [
        "\"পার্ট ৩-এ আমরা ল্যাব ডে ৩ এর আলোকে সিমুলেশন অ্যান্ড স্টোকাস্টিক মডেলিংয়ের মূল ভিত্তি সম্ভাব্যতা বিন্যাস নিয়ে কাজ করেছি।\"",
        "",
        "\"আমরা ইউনিফর্ম ডিস্ট্রিবিউশন এবং নরমাল গাউসিয়ান ডিস্ট্রিবিউশন থেকে স্যাম্পল তৈরি করেছি। ইউনিফর্ম ডিস্ট্রিবিউশনে একটি রেঞ্জের প্রতিটি সংখ্যার সমান সম্ভাবনা থাকে। কিন্তু বাস্তব অর্থনৈতিক ডেটায় মূল্যের পরিবর্তন ইউনিফর্ম হয় না, বরং তা নরমাল ডিস্ট্রিবিউশন অনুসরণ করে যেখানে কেন্দ্রীয় গড়ের আশেপাশে ঘনত্ব সবচেয়ে বেশি থাকে।\"",
        "",
        "\"এই অংশের সবচেয়ে গুরুত্বপূর্ণ বৈজ্ঞানিক দিক হলো র্যান্ডম সীড (`np.random.seed`) এর প্রয়োগ। সিমুলেশন সফটওয়্যারে কম্পিউটার যে র্যান্ডম সংখ্যা তৈরি করে তা সিউডো-র্যান্ডম। আমরা যদি সীড ফিক্স না করি, তবে প্রতিবার রান করলে ভিন্ন ভিন্ন ফলাফল আসবে। আমরা সীড ফিক্স করার মাধ্যমে বৈজ্ঞানিক পুনরাবৃত্তি বা Reproducibility নিশ্চিত করেছি।\""
    ], title="মুখে বলার স্ক্রিপ্ট (Part 3 Presentation Speech in Bangla)", is_viva=False)

    add_custom_heading(doc, "প্রত্যাশিত ভাইভা প্রশ্নোত্তর: পার্ট ৩ সম্ভাব্যতা বিন্যাস", level=2)

    add_callout(doc, [
        "প্রশ্ন ১: সিমুলেশন গবেষণায় র্যান্ডম সীড (Random Seed) সেট করা কেন বাধ্যতামূলক?",
        "উত্তর: সিমুলেশনে ব্যবহৃত অ্যালগরিদমগুলো গাণিতিক সূত্রের মাধ্যমে সিউডো-র্যান্ডম সিকোয়েন্স তৈরি করে। সীড হলো সেই সিকোয়েন্সের সূচনা বিন্দু (Initial State)। সীড ফিক্সড রাখলে শিক্ষক বা অন্য কোনো গবেষক যখন কোডটি রান করবেন, তিনি হুবহু একই র্যান্ডম ভ্যালু এবং একই ফলাফল পাবেন। সীড ছাড়া কোনো সিমুলেশন গবেষণা পিয়ার-রিভিউ বা অডিটে গ্রহণযোগ্য হয় না।",
        "",
        "প্রশ্ন ২: Probability Density Function (PDF) এবং Cumulative Distribution Function (CDF) এর পার্থক্য কী?",
        "উত্তর: PDF বা f(x) নির্দেশ করে একটি অবিচ্ছিন্ন চলক কোনো নির্দিষ্ট মানের সন্নিকটে থাকার আপেক্ষিক ঘনত্ব বা সম্ভাবনা হার। আর CDF বা F(x) = P(X <= x) নির্দেশ করে চলকের মান একটি নির্দিষ্ট বিন্দুর সমান বা তার কম হওয়ার মোট পুঞ্জীভূত সম্ভাবনা।"
    ], title="ভাইভা ডিফেন্স: পার্ট ৩ সম্ভাব্যতা বিন্যাস", is_viva=True)

    # =========================================================================
    # SECTION 5: PART 4 - HYPOTHESIS TESTING: ONE-SAMPLE T-TEST
    # =========================================================================
    add_custom_heading(doc, "Section 5: Part 4 - Hypothesis Testing: One-Sample t-Test (পার্ট ৪: ওয়ান-স্যাম্পল টি-টেস্ট)", level=1)
    
    add_body_paragraph(doc, 
        "ল্যাব ডে ৬ এর ৬-ধাপ বিশিষ্ট কাঠামো কঠোরভাবে মেনে পরীক্ষা করা হয়েছে যে, খাদ্যপণ্যের জাতীয় রমজান মূল্যবৃদ্ধির গড় পরিসংখ্যানগতভাবে শূন্যের চেয়ে তাৎপর্যপূর্ণভাবে বেশি কিনা।",
        bold_prefix="পার্ট ৪ এর সারসংক্ষেপ: "
    )

    add_callout(doc, [
        "স্লাইড শিরোনাম: Part 4 - Hypothesis Testing: One-Sample t-Test (Lab Day 6)",
        "১. গবেষণা প্রশ্ন: বাংলাদেশে রমজান মাসে খাদ্যপণ্যের গড় মূল্যবৃদ্ধি কি তাৎপর্যপূর্ণভাবে শূন্যের চেয়ে বেশি (H0: mu = 0)?",
        "২. ৬টি সুনির্দিষ্ট বৈজ্ঞানিক ধাপ:",
        "   - ধাপ ১ (Dataset): জাতীয় সিরিজের ৮০টি পণ্যের রমজান সার্জ ডেটা।",
        "   - ধাপ ২ (Population Mean): হাইপোথিসাইজড নাল গড় mu_0 = 0.00।",
        "   - ধাপ ৩ (t-Test Execution): scipy.stats.ttest_1samp প্রয়োগ।",
        "   - ধাপ ৪ (Results): স্যাম্পল গড় = +০.০০৫১ (+০.৫১%), t-Statistic = 0.82, df = 79, p-Value = 0.4133।",
        "   - ধাপ ৫ (Conclusion): যেহেতু p-Value (0.4133) > alpha (0.05), তাই আমরা নাল হাইপোথিসিস বাতিল করতে ব্যর্থ হয়েছি (Fail to reject H0)।",
        "   - ধাপ ৬ (Visualization): স্যাম্পল গড় বনাম হাইপোথিসাইজড গড়ের ত্রুটি বারসহ কলাম চার্ট।"
    ], title="স্লাইড ৫: পার্ট ৪ স্লাইড আউটলাইন", is_viva=False)

    add_callout(doc, [
        "\"সম্মানিত শিক্ষকবৃন্দ, পার্ট ৪-এ আমরা আমাদের প্রকল্পের সবচেয়ে গুরুত্বপূর্ণ পরিসংখ্যানগত পরীক্ষা সম্পন্ন করেছি: ওয়ান-স্যাম্পল টি-টেস্ট।\"",
        "",
        "\"আমাদের গবেষণার হাইপোথিসিস ছিল: রমজান মাসে পণ্যের গড় মূল্যবৃদ্ধি কি পরিসংখ্যানগতভাবে শূন্য থেকে আলাদা? আমাদের নাল হাইপোথিসিস H0: mu = 0, অর্থাৎ গড় মূল্যবৃদ্ধি শূন্য। অল্টারনেটিভ হাইপোথিসিস H1: mu != 0।\"",
        "",
        "\"আমরা ল্যাবের ৬টি সুনির্দিষ্ট ধাপ অনুসরণ করে টেস্ট রান করেছি। আমাদের স্যাম্পল গড় এসেছে +০.৫১%, টেস্ট স্ট্যাটিস্টিক t = 0.82, ডিগ্রি অব ফ্রিডম ৭৯ এবং p-value = 0.4133। যেহেতু আমাদের p-value ৫% সিগনিফিকেন্স লেভেলের চেয়ে অনেক বেশি (p > 0.05), তাই আমরা নাল হাইপোথিসিস বাতিল করতে পারিনি।\"",
        "",
        "\"এর বাস্তব অর্থনৈতিক তাৎপর্য হলো: জাতীয়ভাবে রমজানের প্রাক্কালে সকল পণ্যের সম্মিলিত গড় মূল্যবৃদ্ধি এমন কোনো অস্বাভাবিক মাত্রায় পৌঁছায় না যা সাধারণ বাজারের সাধারণ ওঠানামা থেকে বিচ্ছিন্ন। তবে পণ্যভেদে ডালে দাম বাড়ে কিন্তু তেলে দাম কমে, যা সামগ্রিক গড়কে নিরপেক্ষ রাখে।\""
    ], title="মুখে বলার স্ক্রিপ্ট (Part 4 Presentation Speech in Bangla)", is_viva=False)

    add_custom_heading(doc, "প্রত্যাশিত ভাইভা প্রশ্নোত্তর: পার্ট ৪ ওয়ান-স্যাম্পল টি-টেস্ট", level=2)

    add_callout(doc, [
        "প্রশ্ন ১: p-value = 0.4133 হওয়ায় নাল হাইপোথিসিস বাতিল হলো না। এর মানে কি রমজানে নিত্যপণ্যের দাম বাড়ে না?",
        "উত্তর: চমৎকার প্রশ্ন স্যার। নাল হাইপোথিসিস বাতিল না হওয়ার মানে এই নয় যে কোনো পণ্যের দাম বাড়ে না। বরং এর অর্থ হলো, খাদ্যপণ্যের বাস্কেটে সব পণ্যের আচরণ এক রকম নয়। মসুর ডালে গড়ে প্রায় ২% দাম বাড়ে এবং চালে ১% দাম বাড়ে, কিন্তু আন্তর্জাতিক আমদানি ও কর ছাড়ের কারণে পাম তেলে গড়ে দাম হ্রাস পায় (-০.৭০%)। ফলে যখন আমরা ৪টি পণ্যের ৮০টি স্যাম্পল একত্রিত করে সামগ্রিক গড় দেখি, তখন ধনাত্মক ও ঋণাত্মক প্রভাব কাটাকাটি হয়ে গড় প্রায় শূন্যের কাছাকাছি থাকে। অর্থাৎ সার্বিক খাদ্য সূচকে রমজানের মূল্যবৃদ্ধি বিচ্ছিন্ন কোনো অস্বাভাবিক ঘটনা নয়।",
        "",
        "প্রশ্ন ২: ওয়ান-স্যাম্পল টি-টেস্টের t-স্ট্যাটিস্টিকের সূত্রটি বলুন।",
        "উত্তর: সূত্রটি হলো:",
        "t = (x_bar - mu_0) / (s / sqrt(n))",
        "এখানে x_bar হলো স্যাম্পল গড়, mu_0 হলো অনুমিত পপুলেশন গড় (০.০), s হলো স্যাম্পল স্ট্যান্ডার্ড ডেভিয়েশন, এবং n হলো স্যাম্পল সাইজ।",
        "",
        "প্রশ্ন ৩: p-value এবং সিগনিফিকেন্স লেভেল alpha = 0.05 এর সম্পর্ক কী?",
        "উত্তর: সিগনিফিকেন্স লেভেল alpha = 0.05 হলো টাইপ ১ এরর বা ভুলবশত সত্য নাল হাইপোথিসিস বাতিল করার সর্বোচ্চ অনুমোদিত ঝুঁকি (৫%)। p-value হলো নাল হাইপোথিসিস সত্য থাকা অবস্থায় আমাদের পর্যবেক্ষিত বা তার চেয়ে চরম ফলাফল পাওয়ার সম্ভাবনা। যদি p-value < alpha হয়, তবে নাল হাইপোথিসিস বাতিল করা হয়। অন্যথায় বাতিল করা যায় না।"
    ], title="ভাইভা ডিফেন্স: পার্ট ৪ ওয়ান-স্যাম্পল টি-টেস্ট", is_viva=True)

    # =========================================================================
    # SECTION 6: PART 5 - HYPOTHESIS TESTING: TWO-SAMPLE T-TEST
    # =========================================================================
    add_custom_heading(doc, "Section 6: Part 5 - Hypothesis Testing: Two-Sample t-Test (পার্ট ৫: টু-স্যাম্পল টি-টেস্ট)", level=1)
    
    add_body_paragraph(doc, 
        "ল্যাব ডে ৬ এর আওতায় পুল্ড ভ্যারিয়েন্স (Pooled Variance) ব্যবহার করে রমজান মাসের ৮৪টি মূল্য পরিবর্তন এবং সাধারণ অ-রমজান মাসের ৮৬৮টি মূল্য পরিবর্তনের মধ্যে স্বতন্ত্র টু-স্যাম্পল টি-টেস্ট সম্পন্ন করা হয়েছে।",
        bold_prefix="পার্ট ৫ এর সারসংক্ষেপ: "
    )

    add_callout(doc, [
        "স্লাইড শিরোনাম: Part 5 - Two-Sample t-Test with Pooled Variance (Lab Day 6)",
        "১. লক্ষ্য: রমজান মাসের খাদ্য মূল্য পরিবর্তন বনাম অ-রমজান মাসের স্বাভাবিক মূল্য পরিবর্তনের তুলনা।",
        "২. ডেটাসেট:",
        "   - স্যাম্পল ১ (রমজান ফ্ল্যাগ মাস): n1 = 84 টি পর্যবেক্ষণ।",
        "   - স্যাম্পল ২ (অ-রমজান সাধারণ মাস): n2 = 868 টি পর্যবেক্ষণ।",
        "৩. গাণিতিক প্যারামিটার:",
        "   - পুল্ড ভ্যারিয়েন্স: sp^2 = [(n1 - 1)s1^2 + (n2 - 1)s2^2] / [n1 + n2 - 2]",
        "   - স্ট্যান্ডার্ড এরর: SE = sqrt(sp^2 * (1/n1 + 1/n2))",
        "   - ডিগ্রি অব ফ্রিডম: df = 84 + 868 - 2 = 950",
        "৪. ফলাফল: t-Statistic = -1.71, p-Value = 0.0876 > 0.05।",
        "৫. ৯৫% কনফিডেন্স ইন্টারভ্যাল: [-0.0163, +0.0011]। ইন্টারভ্যালে ০ অন্তর্ভুক্ত থাকায় নাল হাইপোথিসিস বাতিল হয়নি।"
    ], title="স্লাইড ৬: পার্ট ৫ স্লাইড আউটলাইন", is_viva=False)

    add_callout(doc, [
        "\"পার্ট ৫-এ আমরা টু-স্যাম্পল ইন্ডিপেনডেন্ট টি-টেস্ট সম্পাদন করেছি।\"",
        "",
        "\"আমাদের উদ্দেশ্য ছিল দেখা যে, রমজান মাসের খাদ্যমূল্যের পরিবর্তনের হার কি সাধারণ অ-রমজান মাসের পরিবর্তনের হারের চেয়ে তাৎপর্যপূর্ণভাবে আলাদা? আমরা রমজান মাসের ৮৪টি মাসিক ডেটাকে স্যাম্পল ১ এবং বাকি সাধারণ ৮৬৮টি মাসের ডেটাকে স্যাম্পল ২ হিসেবে নিয়েছি।\"",
        "",
        "\"আমরা ল্যাবের সূত্র মেনে পুল্ড ভ্যারিয়েন্স sp^2 হিসেব করেছি। আমাদের টেস্টে মোট ডিগ্রি অব ফ্রিডম ছিল ৯৫০। ফলাফলে দেখা যায়: টেস্ট স্ট্যাটিস্টিক t = -1.71 এবং p-value = 0.0876। এছাড়া দুটি গড়ের পার্থক্যের ৯৫% কনফিডেন্স ইন্টারভ্যাল এসেছে -১.৬৩% থেকে +০.১১% পর্যন্ত।\"",
        "",
        "\"যেহেতু p-value > 0.05 এবং কনফিডেন্স ইন্টারভ্যালে শূন্য (০) অন্তর্ভুক্ত রয়েছে, তাই আমরা নাল হাইপোথিসিস বাতিল করতে ব্যর্থ হয়েছি। অর্থাৎ ৫% সিগনিফিকেন্স লেভেলে সাধারণ মাসের তুলনায় রমজান মাসে দীর্ঘমেয়াদে মূল্যস্ফীতির হারের কোনো পরিসংখ্যানগত বিচ্যুতি প্রমাণিত হয় না।\""
    ], title="মুখে বলার স্ক্রিপ্ট (Part 5 Presentation Speech in Bangla)", is_viva=False)

    add_custom_heading(doc, "প্রত্যাশিত ভাইভা প্রশ্নোত্তর: পার্ট ৫ টু-স্যাম্পল টি-টেস্ট", level=2)

    add_callout(doc, [
        "প্রশ্ন ১: পুল্ড ভ্যারিয়েন্স (Pooled Variance) কী এবং এটি কখন ব্যবহার করা হয়?",
        "উত্তর: যখন দুটি স্বাধীন স্যাম্পলের পপুলেশন ভ্যারিয়েন্স সমান বলে ধরে নেওয়া হয় (Equal Variance Assumption), তখন উভয় স্যাম্পলের ভ্যারিয়েন্সের একটি ভারযুক্ত গড় (Weighted Average) হিসেব করা হয় যাকে পুল্ড ভ্যারিয়েন্স বলে। এটি ছোট ও বড় উভয় স্যাম্পলের আকার বিবেচনায় নিয়ে ভ্যারিয়েন্সের অধিকতর নির্ভুল অনুমান প্রদান করে।",
        "",
        "প্রশ্ন ২: এখানে ডিগ্রি অব ফ্রিডম n1 + n2 - 2 = 950 কীভাবে হলো?",
        "উত্তর: ডিগ্রি অব ফ্রিডম হলো স্বাধীন পর্যবেক্ষণের সংখ্যা। স্যাম্পল ১ এর গড় হিসেব করার জন্য ১টি এবং স্যাম্পল ২ এর গড় হিসেব করার জন্য ১টি, অর্থাৎ মোট ২টি সীমাবদ্ধতা বা ডিগ্রি অব ফ্রিডম হারায়। তাই মোট ডিগ্রি অব ফ্রিডম হলো (n1 - 1) + (n2 - 1) = n1 + n2 - 2। এখানে 84 + 868 - 2 = 950।",
        "",
        "প্রশ্ন ৩: কনফিডেন্স ইন্টারভ্যালে শূন্য (০) থাকার অর্থ কী?",
        "উত্তর: দুটি গড়ের পার্থক্যের ৯৫% কনফিডেন্স ইন্টারভ্যালে যদি শূন্য অন্তর্ভুক্ত থাকে, তার সরাসরি অর্থ হলো ৯৫% আস্থার সাথে এই সম্ভাবনা উড়িয়ে দেওয়া যায় না যে পপুলেশনে দুটি গড়ের প্রকৃত পার্থক্য শূন্য। সুতরাং দুই স্যাম্পলের গড়ের মধ্যে কোনো সিগনিফিকেন্ট পার্থক্য নেই।"
    ], title="ভাইভা ডিফেন্স: পার্ট ৫ টু-স্যাম্পল টি-টেস্ট", is_viva=True)

    # =========================================================================
    # SECTION 7: PART 6 - CHI-SQUARE GOODNESS-OF-FIT TEST
    # =========================================================================
    add_custom_heading(doc, "Section 7: Part 6 - Chi-Square Goodness-of-Fit Test (পার্ট ৬: কাই-স্কয়ার টেস্ট)", level=1)
    
    add_body_paragraph(doc, 
        "ল্যাব ডে ৬ এর ৮টি ধাপ অনুসরণ করে প্রতিটি পণ্যের রমজান মূল্যবৃদ্ধির ফ্রিকোয়েন্সি বিন্যাসের ওপর কাই-স্কয়ার গুডনেস-অব-ফিট টেস্ট পরিচালনা করা হয়েছে।",
        bold_prefix="পার্ট ৬ এর সারসংক্ষেপ: "
    )

    chi_headers = ["Commodity / Sample", "Tested Dist.", "N", "Bins (k)", "Chi2 Stat", "DF", "Critical (0.05)", "P-Value", "Decision"]
    chi_rows = [
        ["Rice (Coarse)", "Normal", "20", "4", "6.80", "3", "7.81", "0.0786", "Fail to reject H0 (Fit)"],
        ["Lentils (Masur)", "Normal", "20", "4", "1.60", "3", "7.81", "0.6594", "Fail to reject H0 (Fit)"],
        ["Palm Oil", "Normal", "20", "4", "5.20", "3", "7.81", "0.1577", "Fail to reject H0 (Fit)"],
        ["Wheat Flour", "Normal", "20", "4", "5.20", "3", "7.81", "0.1577", "Fail to reject H0 (Fit)"],
        ["Rice (Coarse)", "Uniform", "20", "4", "13.20", "3", "7.81", "0.0042", "Reject H0 (No Fit)"],
        ["Lentils (Masur)", "Uniform", "20", "4", "14.80", "3", "7.81", "0.0020", "Reject H0 (No Fit)"],
        ["Palm Oil", "Uniform", "20", "4", "28.40", "3", "7.81", "0.0000", "Reject H0 (No Fit)"],
        ["Wheat Flour", "Uniform", "20", "4", "16.80", "3", "7.81", "0.0008", "Reject H0 (No Fit)"]
    ]
    build_table(doc, chi_headers, chi_rows)

    add_callout(doc, [
        "\"পার্ট ৬-এ আমরা কাই-স্কয়ার গুডনেস-অব-ফিট টেস্ট পরিচালনা করেছি।\"",
        "",
        "\"আমাদের উদ্দেশ্য ছিল যাচাই করা: রমজানের মূল্যবৃদ্ধির ডেটা কি নরমাল ডিস্ট্রিবিউশন অনুসরণ করে নাকি ইউনিফর্ম ডিস্ট্রিবিউশন অনুসরণ করে? আমরা প্রতিটি পণ্যের ২০ বছরের ডেটাকে ৪টি সমান কোয়ার্টাইলে ভাগ করেছি। ফলে প্রত্যাশিত ফ্রিকোয়েন্সি Ei = ৫ এবং ডিগ্রি অব ফ্রিডম df = ৪ - ১ = ৩। ৫% সিগনিফিকেন্স লেভেলে ক্রিটিক্যাল ভ্যালু হলো ৭.৮১।\"",
        "",
        "\"আমাদের ফলাফলে দেখা যায়: ৪টি পণ্যের প্রতিটির জন্যই নরমাল ডিস্ট্রিবিউশনের কাই-স্কয়ার স্ট্যাটিস্টিক ক্রিটিক্যাল ভ্যালু ৭.৮১ এর চেয়ে ছোট এসেছে এবং p-value > 0.05 (যেমন মসুর ডালে কাই-স্কয়ার মাত্র ১.৬০, p = 0.6594)। অর্থাৎ খাদ্যপণ্যের মূল্যবৃদ্ধি চমৎকারভাবে নরমাল ডিস্ট্রিবিউশন মেনে চলে।\"",
        "",
        "\"বিপরীতে ইউনিফর্ম ডিস্ট্রিবিউশনের ক্ষেত্রে কাই-স্কয়ার স্ট্যাটিস্টিক ১৩ থেকে ২৮ পর্যন্ত উঠেছে এবং p-value অত্যন্ত ক্ষুদ্র (p < 0.005)। ফলে ইউনিফর্ম বিন্যাসের হাইপোথিসিস সম্পূর্ণ প্রত্যাখ্যাত হয়েছে।\""
    ], title="মুখে বলার স্ক্রিপ্ট (Part 6 Presentation Speech in Bangla)", is_viva=False)

    add_custom_heading(doc, "প্রত্যাশিত ভাইভা প্রশ্নোত্তর: পার্ট ৬ কাই-স্কয়ার টেস্ট", level=2)

    add_callout(doc, [
        "প্রশ্ন ১: কাই-স্কয়ার গুডনেস-অব-ফিট টেস্টের মূল সূত্র এবং উদ্দেশ্য কী?",
        "উত্তর: সূত্রটি হলো:",
        "Chi2 = Sum[ (O_i - E_i)^2 / E_i ]",
        "এখানে O_i হলো i-তম ক্যাটাগরির পর্যবেক্ষিত ফ্রিকোয়েন্সি এবং E_i হলো তাত্ত্বিক মডেল অনুযায়ী প্রত্যাশিত ফ্রিকোয়েন্সি। এর উদ্দেশ্য হলো স্যাম্পলের বাস্তব ডিস্ট্রিবিউশন কোনো নির্দিষ্ট তাত্ত্বিক ডিস্ট্রিবিউশনের (যেমন নরমাল বা ইউনিফর্ম) সাথে সামঞ্জস্যপূর্ণ কিনা তা যাচাই করা।",
        "",
        "প্রশ্ন ২: কেন ইউনিফর্ম ডিস্ট্রিবিউশন বাতিল হলো কিন্তু নরমাল ডিস্ট্রিবিউশন গৃহীত হলো?",
        "উত্তর: ইউনিফর্ম ডিস্ট্রিবিউশনে ধরে নেওয়া হয় যে যে কোনো মাত্রার মূল্যবৃদ্ধির সম্ভাবনা সমান। কিন্তু বাস্তব অর্থনীতিতে চরম মূল্যবৃদ্ধি বা চরম মূল্যপতন অত্যন্ত বিরল এবং অধিকাংশ মূল্য পরিবর্তন কেন্দ্রীয় গড়ের কাছাকাছি অবস্থান করে। নরমাল ডিস্ট্রিবিউশনে সেন্ট্রাল পিক ও টেল থাকার কারণে এটি বাস্তব বাজার ডেটার সাথে নিখুঁতভাবে মিলে গেছে, কিন্তু ইউনিফর্ম ডিস্ট্রিবিউশন চরমভাবে ব্যর্থ হয়েছে।",
        "",
        "প্রশ্ন ৩: কাই-স্কয়ার টেস্টের জন্য মিনিমাম এক্সপেক্টেড ফ্রিকোয়েন্সি কত হতে হয়?",
        "উত্তর: কাই-স্কয়ার টেস্টের বৈধতার শর্ত হলো প্রতিটি ক্যাটাগরিতে প্রত্যাশিত ফ্রিকোয়েন্সি E_i ন্যূনতম ৫ বা তার বেশি হতে হবে। আমাদের ২০টি স্যাম্পলকে ৪টি বিনে ভাগ করায় E_i = ২০ / ৪ = ৫ হয়েছে, যা এই শর্ত পুরোপুরি পূরণ করে।"
    ], title="ভাইভা ডিফেন্স: পার্ট ৬ কাই-স্কয়ার টেস্ট", is_viva=True)

    # =========================================================================
    # SECTION 8: PART 7 - MONTE CARLO SIMULATION & PRICE RISK ASSESSMENT
    # =========================================================================
    add_custom_heading(doc, "Section 8: Part 7 - Monte Carlo Simulation & Price Risk (পার্ট ৭: মন্টে কার্লো সিমুলেশন)", level=1)
    
    add_body_paragraph(doc, 
        "ল্যাব ডে ৪ এর কাঠামো অনুসারে র্যান্ডম স্যাম্পলিং লুপের মাধ্যমে আগামী রমজানে চরম মূল্যবৃদ্ধির (১০% এর বেশি) ঝুঁকি প্রাক্কলন এবং সিমুলেশন কনভার্জেন্স মূল্যায়ন করা হয়েছে।",
        bold_prefix="পার্ট ৭ এর সারসংক্ষেপ: "
    )

    mc_headers = ["Sample Size (N)", "Simulated Risk P(>10%)", "Exact Analytical P", "Absolute Error", "Convergence Status"]
    mc_rows = [
        ["1,000", "10.20%", "10.49%", "0.00286", "Initial Exploration"],
        ["5,000", "10.74%", "10.49%", "0.00254", "Stabilizing"],
        ["10,000", "10.57%", "10.49%", "0.00084", "High Precision Match"],
        ["50,000", "10.76%", "10.49%", "0.00272", "Asymptotic Convergence"]
    ]
    build_table(doc, mc_headers, mc_rows)

    add_callout(doc, [
        "\"পার্ট ৭-এ আমরা ল্যাব ডে ৪ এর সিলেবাস অনুসারে একটি পলিসি-লেভেল মন্টে কার্লো সিমুলেশন পরিচালনা করেছি।\"",
        "",
        "\"সরকার বা নীতি-নির্ধারকদের প্রধান ভয়ের জায়গা হলো চরম মূল্যবৃদ্ধি: অর্থাৎ চালের দাম যদি রমজানে ১০% এর বেশি বেড়ে যায়। আমরা ফিটেড নরমাল প্যারামিটার (গড় ১.০৭% এবং স্ট্যান্ডার্ড ডেভিয়েশন ৭.১২%) ব্যবহার করে গাণিতিক তাত্ত্বিক সম্ভাবনা পেয়েছি ১০.৪৯%।\"",
        "",
        "\"এরপর আমরা ১,০০০ থেকে ৫০,০০০ ট্রায়াল পর্যন্ত মন্টে কার্লো সিমুলেশন চালিয়েছি। ১,০০০ ট্রায়ালে সিমুলেটেড সম্ভাবনা আসে ১০.২০%, আর ১০,০০০ ট্রায়ালে তা এসে দাঁড়ায় ১০.৫৭%-এ, যার অ্যাবসলিউট এরর মাত্র ০.০০০৮। এটি পরিসংখ্যানের 'ল অব লার্জ নাম্বার্স' অনুযায়ী সিমুলেশনের চমৎকার কনভার্জেন্স প্রমাণ করে।\"",
        "",
        "\"পলিসি সিদ্ধান্ত হিসেবে এটি প্রকাশ করে যে, প্রতি ১০টি রমজানের মধ্যে অন্তত ১টি রমজানে চালের দাম ১০% এর বেশি মারাত্মকভাবে বাড়ার ঝুঁকি থাকে। তাই খাদ্য অধিদপ্তরের উচিত রমজান শুরুর পূর্বেই অন্তত ১০% বাফার স্টক প্রস্তুত রাখা।\""
    ], title="মুখে বলার স্ক্রিপ্ট (Part 7 Presentation Speech in Bangla)", is_viva=False)

    add_custom_heading(doc, "প্রত্যাশিত ভাইভা প্রশ্নোত্তর: পার্ট ৭ মন্টে কার্লো সিমুলেশন", level=2)

    add_callout(doc, [
        "প্রশ্ন ১: মন্টে কার্লো সিমুলেশন কীভাবে কাজ করে?",
        "উত্তর: মন্টে কার্লো সিমুলেশন একটি কম্পিউটেশনাল অ্যালগরিদম যা সম্ভাব্য ফলাফলের বিন্যাস থেকে সিউডো-র্যান্ডম সংখ্যা স্যাম্পল করে হাজার হাজার কাল্পনিক ভবিষ্যৎ দৃশ্যপট তৈরি করে। প্রতিটি ট্রায়ালে শর্তটি (যেমন সার্জ > ১০%) সত্য কিনা তা পরীক্ষা করা হয় এবং সফল ট্রায়ালের সংখ্যাকে মোট ট্রায়াল N দিয়ে ভাগ করে ঘটনার প্রত্যাশিত সম্ভাবনা নির্ণয় করা হয়।",
        "",
        "প্রশ্ন ২: সিমুলেশন কনভার্জেন্স (Convergence) কী এবং কীভাবে তা নিশ্চিত করেছেন?",
        "উত্তর: কনভার্জেন্স হলো এমন একটি অবস্থা যেখানে স্যাম্পল সাইজ N বৃদ্ধির সাথে সাথে সিমুলেশনের ফলাফল তার তাত্ত্বিক পপুলেশন মানের দিকে স্থির হয় এবং প্রাক্কলন ত্রুটি শূন্যের কাছাকাছি নেমে আসে। আমরা N = ১,০০০, ৫,০০০, ১০,০০০ এবং ৫০,০০০ ট্রায়াল চালিয়ে দেখিয়েছি যে ১০,০০০ ট্রায়ালেই ত্রুটি ০.০০০৮ এ নেমে আসে, যা ল অব লার্জ নাম্বার্স (Law of Large Numbers) নিশ্চিত করে।",
        "",
        "প্রশ্ন ৩: অ্যানালিটিক্যাল প্রোবাবিলিটি ১০.৪৯% কীভাবে বের করেছেন?",
        "উত্তর: আমরা স্ট্যান্ডার্ড নরমাল সিডিএফ রূপান্তর করেছি:",
        "Z = (Threshold - mu) / sigma = (0.10 - 0.0107) / 0.0712 = 1.2542",
        "P(Surge > 0.10) = 1 - Phi(1.2542) = 1 - 0.8951 = 0.1049 বা ১০.৪৯%।"
    ], title="ভাইভা ডিফেন্স: পার্ট ৭ মন্টে কার্লো সিমুলেশন", is_viva=True)

    # =========================================================================
    # SECTION 9: PART 8 - 3D MULTI-COMMODITY TRAJECTORY SIMULATION
    # =========================================================================
    add_custom_heading(doc, "Section 9: Part 8 - 3D Multi-Commodity Trajectory Simulation (পার্ট ৮: ৩ডি সিমুলেশন)", level=1)
    
    add_body_paragraph(doc, 
        "ল্যাব ডে ৮ এর ফ্রেমওয়ার্ক মেনে ৩টি প্রধান খাদ্যপণ্যের (চাল, ডাল, তেল) যৌথ ফেজ-স্পেস গতিপ্রকৃতি ৩ডি স্পেসে ভিজ্যুয়ালাইজ এবং অ্যানিমেট করা হয়েছে।",
        bold_prefix="পার্ট ৮ এর সারসংক্ষেপ: "
    )

    add_callout(doc, [
        "স্লাইড শিরোনাম: Part 8 - 3D Multi-Commodity Trajectory Simulation (Lab Day 8)",
        "১. লক্ষ্য: চাল, ডাল এবং তেলের রমজান মূল্যবৃদ্ধির যৌথ ফেজ-স্পেস স্টেট ট্র্যাজেক্টরি থ্রি-ডাইমেনশনাল স্পেসে অ্যানিমেশন করা।",
        "২. ৩টি অক্ষের সংজ্ঞা:",
        "   - X-অক্ষ: মোটা চালের রমজান সার্জ (Coarse Rice Surge %)",
        "   - Y-অক্ষ: মসুর ডালের রমজান সার্জ (Masur Lentils Surge %)",
        "   - Z-অক্ষ: পাম তেলের রমজান সার্জ (Palm Oil Surge %)",
        "৩. ব্যবহৃত পাইথন লাইব্রেরি: mpl_toolkits.mplot3d (Axes3D) এবং matplotlib.animation (FuncAnimation)।",
        "৪. বাস্তব তাৎপর্য: খাদ্যপণ্যের বাজার ইকুইলিব্রিয়াম কীভাবে একটি পণ্যের দাম বৃদ্ধির সাথে সাথে অন্যান্য পণ্যের সমান্তরাল শিফট ঘটায় তা ৩ডি ফেজ স্পেসে ডাইনামিকালি ফুটে ওঠে।"
    ], title="স্লাইড ৮: পার্ট ৮ স্লাইড আউটলাইন", is_viva=False)

    add_callout(doc, [
        "\"পার্ট ৮-এ আমরা ল্যাব ডে ৮ এর সিলেবাস অনুযায়ী ৩ডি মাল্টি-কমোডিটি ট্র্যাজেক্টরি সিমুলেশন তৈরি করেছি।\"",
        "",
        "\"সাধারণত বাজার বিশ্লেষণ আলাদা আলাদা ২ডি গ্রাফে দেখানো হয়, যেখানে একটি পণ্যের সাথে অন্য পণ্যের যুগপৎ গতিপ্রকৃতি বোঝা যায় না। আমরা চালকে এক্স-অক্ষে, মসুর ডালকে ওয়াই-অক্ষে এবং পাম তেলকে জেড-অক্ষে বসিয়ে একটি ৩ডি স্টেট-স্পেস মডেল তৈরি করেছি।\"",
        "",
        "\"Matplotlib এর Axes3D এবং FuncAnimation ব্যবহার করে আমরা ১০০টি টাইম-স্টেপে একটি স্মুথ ডাইনামিক ফেজ লুপ তৈরি করেছি। এটি চমৎকারভাবে প্রদর্শন করে যে রমজান মাসে খাদ্যপণ্যের যৌথ ভারসাম্য কীভাবে ত্রিমাত্রিক তলে স্থানান্তরিত হয়। এটি আমাদের প্রজেক্টের ভিজ্যুয়ালাইজেশনকে আন্তর্জাতিক একাডেমিক স্ট্যান্ডার্ডে উন্নীত করেছে।\""
    ], title="মুখে বলার স্ক্রিপ্ট (Part 8 Presentation Speech in Bangla)", is_viva=False)

    add_custom_heading(doc, "প্রত্যাশিত ভাইভা প্রশ্নোত্তর: পার্ট ৮ ৩ডি অ্যানিমেশন", level=2)

    add_callout(doc, [
        "প্রশ্ন ১: ২ডি চার্টের পরিবর্তে ৩ডি ফেজ-স্পেস ব্যবহার করার বৈজ্ঞানিক সুবিধা কী?",
        "উত্তর: ২ডি চার্টে প্রতিটি পণ্যের মূল্যবৃদ্ধি পৃথকভাবে দেখতে হয়, কিন্তু বাজারের আসল গতি হলো মাল্টি-কমোডিটি জয়েন্ট সিস্টেম। ৩ডি স্পেসে ৩টি পণ্যের কো-মুভমেন্ট একসাথে পর্যবেক্ষণ করা যায়, যা নির্দেশ করে একটি পণ্যের শক অন্য পণ্যের সাথে মিলে সিস্টেমের সামগ্রিক ইকুইলিব্রিয়াম কোন কোঅর্ডিনেটে নিয়ে যায়।",
        "",
        "প্রশ্ন ২: অ্যানিমেশন তৈরিতে পাইথনের কোন ফাংশনটি মূল ভূমিকা পালন করেছে?",
        "উত্তর: Matplotlib লাইব্রেরির FuncAnimation ফাংশনটি। এটি একটি ইউজার-ডিফাইনড আপডেট ফাংশনকে নির্দিষ্ট ফ্রেম ইন্টারভালে বারবার কল করে ৩ডি প্লটের ডেটা পয়েন্ট নতুন স্থানাঙ্কে আপডেট করে ডাইনামিক মোশন সৃষ্টি করে।"
    ], title="ভাইভা ডিফেন্স: পার্ট ৮ ৩ডি সিমুলেশন", is_viva=True)

    # =========================================================================
    # SECTION 10: DISCUSSION, LIMITATIONS & VIVA DEFENSE STRATEGY
    # =========================================================================
    add_custom_heading(doc, "Section 10: Conclusion & Comprehensive Viva Defense Strategy (উপসংহার ও ভাইভা কৌশল)", level=1)
    
    add_body_paragraph(doc, 
        "প্রেজেন্টেশনের শেষ এক মিনিটে উপসংহার বক্তব্য এবং ভাইভা বোর্ডে পরীক্ষকের যেকোনো জটিল বা ট্রিকি প্রশ্নের মুখে শান্ত ও আত্মবিশ্বাসী থাকার সার্বিক কৌশল।",
        bold_prefix="ভাইভা স্ট্র্যাটেজি: "
    )

    add_callout(doc, [
        "\"পরিশেষে আমরা বলতে পারি, আমাদের সিমুলেশন অ্যান্ড মডেলিং গবেষণাটি বাংলাদেশের রমজানের খাদ্যমূল্য নিয়ে প্রচলিত মিথ এবং বৈজ্ঞানিক বাস্তবতার মধ্যে একটি স্পষ্ট সেতুবন্ধন তৈরি করেছে।\"",
        "",
        "\"আমাদের মূল ফাইন্ডিংস হলো: চালের গড় রমজান সার্জ মাত্র +১.০৭% হলেও ডালের ক্ষেত্রে তা প্রায় +২% এবং ব্যাপক অস্থিরতা থাকে। ওয়ান-স্যাম্পল ও টু-স্যাম্পল টি-টেস্টে সার্বিক খাদ্য বাস্কেটের ক্ষেত্রে মূল্যবৃদ্ধি শূন্য থেকে পরিসংখ্যানগতভাবে আলাদা প্রমাণিত না হলেও নির্দিষ্ট কিছু পণ্যে তীব্র ঝুঁকি বিদ্যমান। মন্টে কার্লো সিমুলেশনে প্রমাণিত হয়েছে আগামী রমজানে চালের মূল্যে ১০% এর বেশি চরম ঝুঁকির সম্ভাবনা প্রায় ১০.৫%।\"",
        "",
        "\"আমাদের গবেষণার সীমাবদ্ধতা হলো: হিজরি ক্যালেন্ডার প্রতি বছর ১১ দিন এগিয়ে আসায় এটি ২০ বছরে সব মৌসুমে সমানভাবে দৃশ্যমান হয়নি এবং এটি নমিনাল প্রাইস ব্যবহার করেছে।\"",
        "",
        "\"আমাদের সিমুলেশন মডেলটি খাদ্য মন্ত্রণালয় ও টিসিবির বাজার নিয়ন্ত্রণে অত্যন্ত কার্যকর ডিসিশন সাপোর্ট টুল হিসেবে ভূমিকা রাখতে পারে। সবাইকে ধন্যবাদ। এখন আমরা সম্মানিত শিক্ষকদের প্রশ্নোত্তরের জন্য প্রস্তুত।\""
    ], title="প্রেজেন্টেশন সমাপ্তি বক্তব্য (Concluding Speech in Bangla)", is_viva=False)

    add_custom_heading(doc, "ভাইভা বোর্ডে সফল হওয়ার গোল্ডেন রুলস (Golden Rules for Viva Defense)", level=2)

    add_callout(doc, [
        "১. প্রশ্নের মাঝে বাধা দেবেন না: শিক্ষক পুরো প্রশ্ন শেষ করার পর ১-২ সেকেন্ড চিন্তা করে শান্তভাবে উত্তর দেওয়া শুরু করুন।",
        "২. কনসেপ্ট ও সূত্রের সমন্বয় করুন: শুধু 'হ্যাঁ' বা 'না' বলবেন না। উত্তরের সাথে সবসময় সংশ্লিষ্ট সূত্র (যেমন: ddof=1, chi2 formula, pooled variance formula) এবং পাইথনের কোড মেথড উল্লেখ করুন।",
        "৩. ট্রিকি প্রশ্নের উত্তর দেওয়ার কৌশল:",
        "   - শিক্ষক যদি বলেন: 'আপনার p-value তো 0.05 এর বেশি, তাহলে আপনার মডেল ব্যর্থ?'",
        "   - আপনি হাসিমুখে আত্মবিশ্বাসের সাথে বলবেন: 'না স্যার, একেবারেই না! নাল হাইপোথিসিস বাতিল না হওয়া কোনো ব্যর্থতা নয়, এটি একটি অত্যন্ত তাৎপর্যপূর্ণ বৈজ্ঞানিক আবিষ্কার। এটি প্রমাণ করে যে রমজানে ঢালাওভাবে সব পণ্যের দাম বাড়ে না, বরং চাল-ডালের মতো সুনির্দিষ্ট কিছু পণ্যে ঝুঁকি সীমাবদ্ধ থাকে, যা নীতি-নির্ধারকদের অপ্রয়োজনীয় আতঙ্ক কমাতে সাহায্য করে।'",
        "৪. নম্রতা ও সত্যবাদিতা: কোনো বিশেষ ফাংশনের ইন্টারনাল অ্যালগরিদম একদম না জানলে বিভ্রান্তিকর উত্তর না দিয়ে বিনীতভাবে বলুন: 'স্যার, এই মুহূর্তে সুনির্দিষ্ট প্যারামিটারটি স্মরণ করতে পারছি না, তবে আমাদের কোডে scipy.stats এর স্ট্যান্ডার্ড মেথড ব্যবহার করা হয়েছে।'"
    ], title="ভাইভা বোর্ডে ফুল মার্কস অর্জনের বিশেষ টিপস", is_viva=True)

    # Save Document
    doc.save(OUTPUT_DOCX)
    print(f"[SUCCESS] Document generated successfully at: {OUTPUT_DOCX}")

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

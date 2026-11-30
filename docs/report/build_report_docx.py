# -*- coding: utf-8 -*-
"""
Build the final project report .docx from REPORT_CORRECTED.md,
using the layout of "Major_Project Final Report 2026-27.docx" (A4, TNR 11.5,
CMRIT header/footer rule, Table Grid tables, roman-numbered front matter).

Run:  python docs/report/build_report_docx.py
"""
import os
import re
import sys
from datetime import date

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
SRC = os.path.join(HERE, "REPORT_CORRECTED.md")
DEFAULT_OUT = os.path.join(os.path.expanduser("~"), "Desktop",
                           "Major_Project_Final_Report_2026-27.docx")

BODY_PT = 11.5
TITLE_UPPER = ("AUTONOMOUS AGRICULTURAL DRONE WITH CONTACT-BASED CHARGING "
               "FOR SMART FARMING")
NAVY = RGBColor(0x1F, 0x37, 0x63)
BLUE = RGBColor(0x2F, 0x54, 0x96)
GREY = RGBColor(0x59, 0x59, 0x59)

PPR_AFTER_SHD = (
    "w:tabs", "w:suppressAutoHyphens", "w:kinsoku", "w:wordWrap",
    "w:overflowPunct", "w:topLinePunct", "w:autoSpaceDE", "w:autoSpaceDN",
    "w:bidi", "w:adjustRightInd", "w:snapToGrid", "w:spacing", "w:ind",
    "w:contextualSpacing", "w:mirrorIndents", "w:suppressOverlap", "w:jc",
    "w:textDirection", "w:textAlignment", "w:textboxTightWrap",
    "w:outlineLvl", "w:divId", "w:cnfStyle", "w:rPr", "w:sectPr",
    "w:pPrChange",
)


# --------------------------------------------------------------------------- #
# low-level XML helpers
# --------------------------------------------------------------------------- #
def set_shading(par, fill):
    pPr = par._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    pPr.insert_element_before(shd, *PPR_AFTER_SHD)


def set_border(par, edge, style, color, size="18", space="1"):
    pPr = par._p.get_or_add_pPr()
    pBdr = pPr.find(qn("w:pBdr"))
    if pBdr is None:
        pBdr = OxmlElement("w:pBdr")
        pPr.insert_element_before(pBdr, *PPR_AFTER_SHD)
    el = OxmlElement("w:" + edge)
    el.set(qn("w:val"), style)
    el.set(qn("w:sz"), size)
    el.set(qn("w:space"), space)
    el.set(qn("w:color"), color)
    pBdr.append(el)


def cell_shading(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tcPr.insert_element_before(
        shd, "w:noWrap", "w:tcMar", "w:textDirection", "w:tcFitText",
        "w:vAlign", "w:hideMark",
    )


def repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    trPr.append(el)


def cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    el = OxmlElement("w:cantSplit")
    el.set(qn("w:val"), "true")
    trPr.append(el)


def add_field(par, instr, placeholder="1", size=9):
    r = par.add_run()
    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "begin")
    r._r.append(fc)

    r = par.add_run()
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = " %s " % instr
    r._r.append(it)

    r = par.add_run()
    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "separate")
    r._r.append(fc)

    r = par.add_run(placeholder)

    r = par.add_run()
    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "end")
    r._r.append(fc)

    for run in par.runs:
        run.font.name = "Times New Roman"
        run.font.size = Pt(size)


def set_page_numbering(section, fmt=None, start=None):
    sectPr = section._sectPr
    el = sectPr.find(qn("w:pgNumType"))
    if el is None:
        el = OxmlElement("w:pgNumType")
        sectPr.insert_element_before(
            el, "w:cols", "w:formProt", "w:vAlign", "w:noEndnote",
            "w:titlePg", "w:textDirection", "w:bidi", "w:rtlGutter",
            "w:docGrid", "w:printerSettings", "w:sectPrChange",
        )
    if fmt:
        el.set(qn("w:fmt"), fmt)
    if start is not None:
        el.set(qn("w:start"), str(start))


def set_page_border(section):
    sectPr = section._sectPr
    if sectPr.find(qn("w:pgBorders")) is not None:
        return
    pgb = OxmlElement("w:pgBorders")
    pgb.set(qn("w:offsetFrom"), "page")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "24")
        el.set(qn("w:space"), "24")
        el.set(qn("w:color"), "auto")
        pgb.append(el)
    sectPr.insert_element_before(
        pgb, "w:lnNumType", "w:pgNumType", "w:cols", "w:formProt", "w:vAlign",
        "w:noEndnote", "w:titlePg", "w:textDirection", "w:bidi",
        "w:rtlGutter", "w:docGrid", "w:printerSettings", "w:sectPrChange",
    )


def force_update_fields(doc):
    settings = doc.settings.element
    el = OxmlElement("w:updateFields")
    el.set(qn("w:val"), "true")
    compat = settings.find(qn("w:compat"))
    if compat is not None:
        compat.addprevious(el)
    else:
        settings.append(el)


# --------------------------------------------------------------------------- #
# inline markdown -> runs
# --------------------------------------------------------------------------- #
INLINE = re.compile(r"(\*\*.+?\*\*|`[^`]+`|\*[^*\n]+?\*)")


def add_runs(par, text, size=BODY_PT, bold=False, italic=False):
    pos = 0
    for m in INLINE.finditer(text):
        if m.start() > pos:
            _run(par, text[pos:m.start()], size, bold, italic)
        tok = m.group(0)
        if tok.startswith("**"):
            _run(par, tok[2:-2], size, True, italic)
        elif tok.startswith("`"):
            r = par.add_run(tok[1:-1])
            r.font.name = "Consolas"
            r.font.size = Pt(size - 1)
            r.bold = bold
        else:
            _run(par, tok[1:-1], size, bold, True)
        pos = m.end()
    if pos < len(text):
        _run(par, text[pos:], size, bold, italic)


def _run(par, text, size, bold, italic):
    if not text:
        return
    r = par.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic


# --------------------------------------------------------------------------- #
# markdown table -> docx table
# --------------------------------------------------------------------------- #
def split_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]


def is_sep(cells):
    return all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c)


def add_table(doc, rows):
    header, body = rows[0], rows[1:]
    ncol = len(header)
    # a lead-in sentence ending in a colon should not be stranded above the table
    if doc.paragraphs:
        last = doc.paragraphs[-1]
        if last.text.rstrip().endswith(":") and last.style.name == "Normal":
            last.paragraph_format.keep_with_next = True
    table = doc.add_table(rows=1, cols=ncol)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True

    hdr = table.rows[0]
    repeat_header(hdr)
    cant_split(hdr)
    for i, txt in enumerate(header):
        cell = hdr.cells[i]
        cell_shading(cell, "DCE6F1")
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        # keep the header on the same page as the first data row
        p.paragraph_format.keep_with_next = True
        add_runs(p, txt, size=9.5, bold=True)

    for row in body:
        r = table.add_row()
        cant_split(r)
        for i in range(ncol):
            txt = row[i] if i < len(row) else ""
            p = r.cells[i].paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            add_runs(p, txt, size=9.5)

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(4)
    sp.paragraph_format.space_before = Pt(0)
    return table


# --------------------------------------------------------------------------- #
# document-level styles
# --------------------------------------------------------------------------- #
def setup_styles(doc):
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(BODY_PT)
    rpr = normal.element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.append(rf)
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), "Times New Roman")
    pf = normal.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(7)
    pf.line_spacing = 1.12

    specs = {
        "Heading 1": (16, True, BLUE, 14, 8),
        "Heading 2": (13, True, BLUE, 12, 5),
        "Heading 3": (12, True, NAVY, 10, 4),
        "Heading 4": (11.5, True, NAVY, 8, 3),
    }
    for name, (size, bold, color, before, after) in specs.items():
        st = doc.styles[name]
        st.font.name = "Times New Roman"
        st.font.size = Pt(size)
        st.font.bold = bold
        st.font.color.rgb = color
        st.font.italic = False
        rpr = st.element.get_or_add_rPr()
        rf = rpr.find(qn("w:rFonts"))
        if rf is None:
            rf = OxmlElement("w:rFonts")
            rpr.append(rf)
        for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
            rf.set(qn(a), "Times New Roman")
        pf = st.paragraph_format
        pf.space_before = Pt(before)
        pf.space_after = Pt(after)
        pf.keep_with_next = True
        pf.line_spacing = 1.0

    for name in ("List Bullet", "List Bullet 2", "List Number"):
        try:
            st = doc.styles[name]
            st.font.name = "Times New Roman"
            st.font.size = Pt(BODY_PT)
        except KeyError:
            pass


def setup_page(section):
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)
    section.header_distance = Inches(0.4)
    section.footer_distance = Inches(0.5)


def style_header(section):
    section.header.is_linked_to_previous = False
    p = section.header.paragraphs[0]
    p.text = ""
    p.paragraph_format.tab_stops.add_tab_stop(Inches(6.27), WD_TAB_ALIGNMENT.RIGHT)
    r = p.add_run(TITLE_UPPER)
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(8)
    r2 = p.add_run("\t2026-27")
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(9)
    set_border(p, "bottom", "thickThinSmallGap", "C45911")


def style_footer(section, with_dept=True):
    section.footer.is_linked_to_previous = False
    p = section.footer.paragraphs[0]
    p.text = ""
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if with_dept else WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.tab_stops.add_tab_stop(Inches(6.27), WD_TAB_ALIGNMENT.RIGHT)
    if with_dept:
        r = p.add_run("Dept. of ECE CMRIT\t")
        r.font.name = "Times New Roman"
        r.font.size = Pt(9)
        set_border(p, "top", "thinThickSmallGap", "C45911")
    add_field(p, "PAGE   \\* MERGEFORMAT")


# --------------------------------------------------------------------------- #
# figures
# --------------------------------------------------------------------------- #
def add_figure(doc, filename, width_in, caption, max_h_in=None):
    path = os.path.join(FIG, filename)
    if not os.path.exists(path):
        print("  ! missing figure:", path)
        return
    if max_h_in:
        from PIL import Image
        iw, ih = Image.open(path).size
        if width_in * ih / iw > max_h_in:
            width_in = max_h_in * iw / ih
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Inches(width_in))

    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_after = Pt(10)
    r = cap.add_run(caption)
    r.italic = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(10)


FIG_FILES = {
    "3.1": ("fig_3_1_block_diagram.png", 6.25, None),
    "4.1": ("fig_4_1_pixhawk.png", 3.2, 2.5),
    "4.2": ("fig_4_2_frame.png", 3.4, 3.0),
    "4.3": ("fig_4_3_gnss.png", 3.2, 3.0),
    "4.4": ("image5.png", 3.4, 3.0),
    "4.5": ("fig_4_5_gimbal.png", 2.6, 3.0),
    "4.6": ("fig_4_6_charging_layout.png", 3.9, None),
    "5.1": ("image8.png", 4.7, None),
    "5.2": ("image9.png", 4.2, None),
    "5.3": ("image11.png", 6.2, None),
    "5.4": ("image10.png", 4.7, None),
    "6.1": ("image12.png", 4.6, None),
}

FIG_CAPTION = re.compile(r"^\*\*Fig\.\s*(\d+\.\d+):\s*(.+?)\*\*$")


# --------------------------------------------------------------------------- #
# cover page
# --------------------------------------------------------------------------- #
def cover(doc):
    def line(text, size, bold=False, italic=False, before=0, after=0,
             caps=False, color=None):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        r = p.add_run(text)
        r.bold = bold
        r.italic = italic
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        if color is not None:
            r.font.color.rgb = color
        return p

    line("CMR INSTITUTE OF TECHNOLOGY", 20, True, before=18, after=2)
    line("BENGALURU – 560037", 12, True, after=2)
    line("(Affiliated to Visvesvaraya Technological University, Belagavi)", 10,
         italic=True, after=16)
    line("DEPARTMENT OF ELECTRONICS AND COMMUNICATION ENGINEERING", 12, True,
         after=28)

    line("A MAJOR PROJECT REPORT ON", 11, True, after=10)
    line("AUTONOMOUS AGRICULTURAL DRONE WITH CONTACT-BASED CHARGING",
         18, True, after=2, color=NAVY)
    line("FOR SMART FARMING", 18, True, after=18, color=NAVY)

    line("Submitted in partial fulfilment of the requirements for the award of the degree of",
         10.5, italic=True, after=4)
    line("BACHELOR OF ENGINEERING", 13, True, after=2)
    line("in", 10.5, italic=True, after=2)
    line("ELECTRONICS AND COMMUNICATION ENGINEERING", 12, True, after=26)

    line("Submitted by", 11, italic=True, after=4)
    line("[Student Name 1]        [USN 1]", 11.5, True, after=2)
    line("[Student Name 2]        [USN 2]", 11.5, True, after=18)

    line("Under the guidance of", 11, italic=True, after=4)
    line("[Guide Name]", 11.5, True, after=1)
    line("[Designation], Department of ECE", 10.5, after=24)

    line("Academic Year 2026–27", 12, True, after=0)


# --------------------------------------------------------------------------- #
# main build
# --------------------------------------------------------------------------- #
def build(out_path):
    lines = open(SRC, encoding="utf-8").read().split("\n")

    doc = Document()
    setup_styles(doc)
    setup_page(doc.sections[0])

    # ---- section 1: cover (bordered, no header/footer)
    set_page_border(doc.sections[0])
    cover(doc)

    # ---- section 2: table of contents, roman numerals
    sec_toc = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_page(sec_toc)
    set_page_border(sec_toc)
    set_page_numbering(sec_toc, fmt="lowerRoman", start=1)
    sec_toc.header.is_linked_to_previous = False
    style_footer(sec_toc, with_dept=False)

    h = doc.add_paragraph()
    h.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h.paragraph_format.space_after = Pt(14)
    r = h.add_run("TABLE OF CONTENTS")
    r.bold = True
    r.font.name = "Times New Roman"
    r.font.size = Pt(15)
    r.font.color.rgb = NAVY

    toc = doc.add_paragraph()
    toc.paragraph_format.line_spacing = 1.4
    r1 = toc.add_run()
    fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "begin")
    r1._r.append(fc)
    r2 = toc.add_run()
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve")
    it.text = ' TOC \\o "1-3" \\h \\z \\u '
    r2._r.append(it)
    r3 = toc.add_run()
    fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "separate")
    r3._r.append(fc)
    r4 = toc.add_run("Right-click here and choose \u201cUpdate Field\u201d to build "
                     "the table of contents.")
    r4.italic = True
    r4.font.size = Pt(10.5)
    r4.font.name = "Times New Roman"
    r5 = toc.add_run()
    fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "end")
    r5._r.append(fc)

    # ---- section 3: body, arabic page numbers
    sec_body = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_page(sec_body)
    set_page_numbering(sec_body, fmt="decimal", start=1)
    style_header(sec_body)
    style_footer(sec_body, with_dept=True)

    # ---- parse and emit
    started = False
    in_code = False
    skip_code = False
    code_buf = []
    table_buf = []
    prev_h1_chapter = False
    first_h1 = True
    n_tables = 0
    n_figs = 0

    def flush_table():
        nonlocal table_buf, n_tables
        if not table_buf:
            return
        rows = [r for r in table_buf if not is_sep(split_row(r))]
        table_buf = []
        if len(rows) >= 2:
            add_table(doc, [split_row(r) for r in rows])
            n_tables += 1

    def flush_code():
        nonlocal code_buf
        if not code_buf:
            return
        for i, ln in enumerate(code_buf):
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent = Inches(0.3)
            pf.space_before = Pt(0)
            pf.space_after = Pt(0)
            pf.line_spacing = 1.0
            set_shading(p, "F4F6F8")
            r = p.add_run(ln if ln.strip() else " ")
            r.font.name = "Consolas"
            r.font.size = Pt(9)
        sp = doc.add_paragraph()
        sp.paragraph_format.space_after = Pt(6)
        sp.paragraph_format.space_before = Pt(0)
        code_buf = []

    i = 0
    while i < len(lines):
        raw = lines[i]
        line = raw.rstrip()
        i += 1

        if line.strip().startswith("```"):
            if in_code:
                in_code = False
                flush_code()
            else:
                in_code = True
                code_buf = []
                skip_code = line.strip()[3:].strip().lower() == "mermaid"
            continue

        if in_code:
            if not skip_code:
                code_buf.append(raw)
            continue

        if not started:
            if line.startswith("# CHAPTER 1"):
                started = True
            else:
                continue

        if line.startswith("|"):
            table_buf.append(line)
            continue
        else:
            flush_table()

        if not line.strip():
            continue

        if line.strip() == "---":
            continue

        # headings
        m = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m:
            level = len(m.group(1))
            text = m.group(2).strip()

            if level == 1:
                # part heading: CHAPTER n / REFERENCES / APPENDIX x
                if text.lower().startswith("chapter"):
                    p = doc.add_paragraph(style="Heading 1")
                    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                    if not first_h1:
                        p.paragraph_format.page_break_before = True
                    p.add_run(text)
                    prev_h1_chapter = True
                    first_h1 = False
                    continue
                else:
                    p = doc.add_paragraph(style="Heading 1")
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.paragraph_format.page_break_before = True
                    p.add_run(text)
                    prev_h1_chapter = False
                    continue

            if level == 2:
                if prev_h1_chapter:
                    p = doc.add_paragraph(style="Heading 1")
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.add_run(text)
                    prev_h1_chapter = False
                else:
                    p = doc.add_paragraph(style="Heading 2")
                    p.add_run(text)
                continue

            if level == 3:
                p = doc.add_paragraph(style="Heading 2")
                p.add_run(text)
                continue

            if level == 4:
                if text.startswith("Table "):
                    p = doc.add_paragraph()
                    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                    p.paragraph_format.space_before = Pt(10)
                    p.paragraph_format.space_after = Pt(4)
                    p.paragraph_format.keep_with_next = True
                    add_runs(p, "**%s**" % text, size=10.5)
                    continue
                if not re.match(r"^\d", text):
                    # unnumbered run-in heading: bold paragraph, not a TOC entry
                    p = doc.add_paragraph()
                    p.paragraph_format.space_before = Pt(8)
                    p.paragraph_format.space_after = Pt(3)
                    p.paragraph_format.keep_with_next = True
                    add_runs(p, "**%s**" % text, size=BODY_PT)
                    continue
                p = doc.add_paragraph(style="Heading 3")
                p.add_run(text)
                continue

        # figure caption: emit the image, then the caption beneath it
        mfig = FIG_CAPTION.match(line.strip())
        if mfig:
            num, cap_text = mfig.group(1), mfig.group(2).strip()
            spec = FIG_FILES.get(num)
            if spec:
                add_figure(doc, spec[0], spec[1],
                           "Fig. %s: %s" % (num, cap_text), spec[2])
                n_figs += 1
            continue

        # table caption  **Table 6.1: ...**
        if re.match(r"^\*\*Table\s+\d", line):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            add_runs(p, line, size=10.5)
            for r in p.runs:
                r.bold = True
            continue

        # numbered list item — indented, hanging indent, tight spacing
        if re.match(r"^\d+\.\s+", line):
            p = doc.add_paragraph()
            pf = p.paragraph_format
            pf.left_indent = Inches(0.35)
            pf.first_line_indent = Inches(-0.25)
            pf.space_before = Pt(0)
            pf.space_after = Pt(3)
            pf.line_spacing = 1.1
            add_runs(p, line)
            continue

        # bullets
        if re.match(r"^[-*]\s+", line):
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.1
            add_runs(p, re.sub(r"^[-*]\s+", "", line))
            continue

        # blockquote
        if line.startswith(">"):
            txt = re.sub(r"^>\s?", "", line)
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.4)
            p.paragraph_format.right_indent = Inches(0.3)
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(6)
            set_border(p, "left", "single", "C45911", size="18", space="8")
            add_runs(p, txt, size=10.5, italic=True)
            continue

        # ordinary paragraph
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(7)
        add_runs(p, line)

    flush_table()
    if in_code:
        flush_code()

    force_update_fields(doc)

    props = doc.core_properties
    props.title = ("Autonomous Agricultural Drone with Contact-Based Charging "
                   "for Smart Farming")
    props.subject = "Major Project Report 2026-27"
    props.author = "Department of ECE, CMRIT"
    props.keywords = ("UAV, ArduPilot, MAVLink, ONNX, crop disease, "
                      "precision agriculture, contact charging")

    doc.save(out_path)
    print("saved:", out_path)
    print("tables:", n_tables, "| figures:", n_figs)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_OUT
    build(out)

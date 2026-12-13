"""
Generate the free project report (DOCX) and presentation (PPTX) templates
served at /project-report-templates/ (Task 22, CT-02).

Dev-only tool. Needs python-docx and python-pptx, which are NOT runtime
dependencies (not in requirements.txt):

    python -m pip install python-docx python-pptx
    python tools/make_report_templates.py

Writes mainapp/static/mainapp/downloads/project-report-template.docx and
project-presentation-template.pptx. Re-run after editing the text below.
"""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor
from pptx import Presentation
from pptx.util import Inches
from pptx.util import Pt as PPt

OUT = Path(__file__).resolve().parent.parent / "mainapp" / "static" / "mainapp" / "downloads"
GREY = RGBColor(0x6B, 0x72, 0x80)

# ---------------------------------------------------------------- DOCX

CHAPTERS = [
    ("1. Introduction", [
        ("1.1 Background", "Describe the area your project belongs to and why it matters today."),
        ("1.2 Problem statement", "State the problem in one or two clear sentences: who faces it, and what goes wrong now."),
        ("1.3 Objectives", "List 3–5 measurable objectives, e.g. \"To detect gas leakage and send an alert within 10 seconds.\""),
        ("1.4 Scope", "Say what the project covers and what it does not."),
        ("1.5 Organisation of the report", "One line about what each following chapter contains."),
    ]),
    ("2. Literature Survey", [
        ("2.1 Existing work", "Summarise 8–15 papers, products or projects in your own words: what each did and its limitation. Cite each one, e.g. [1]."),
        ("2.2 Research gap", "Explain what is missing in existing work and how your project addresses it."),
    ]),
    ("3. System Design and Methodology", [
        ("3.1 Block diagram", "Insert the block diagram (Fig. 3.1) and explain every block and the signals between them."),
        ("3.2 Component / tool selection", "For each major component or tool, compare it with alternatives in a small table and justify your choice."),
        ("3.3 Circuit / architecture / design calculations", "Hardware: circuit diagram and power calculations. Software: architecture and data flow. Mechanical: design calculations and drawings."),
        ("3.4 Flowchart / algorithm", "Insert the flowchart of the program logic or the algorithm steps."),
    ]),
    ("4. Implementation", [
        ("4.1 Hardware / mechanical build", "How the system was assembled, with photos of the build."),
        ("4.2 Software", "Tools, languages and versions used; describe key modules with short code snippets (full code goes in the appendix)."),
        ("4.3 Challenges faced", "Problems you met during the build and how you solved them."),
    ]),
    ("5. Results and Discussion", [
        ("5.1 Results", "Tables of readings, graphs, screenshots and measured accuracy or performance. Report the values you actually measured."),
        ("5.2 Discussion", "Explain the results, compare them with your objectives and with existing solutions, and explain any errors."),
    ]),
    ("6. Applications, Advantages and Limitations", [
        ("6.1 Applications", "Where the project can be used."),
        ("6.2 Advantages", "What it does better than alternatives."),
        ("6.3 Limitations", "Honest limits: range, accuracy, cost, power, dataset size, prototype scale."),
    ]),
    ("7. Conclusion and Future Scope", [
        ("7.1 Conclusion", "Restate the problem, what you built and whether each objective was met (half a page)."),
        ("7.2 Future scope", "Two or three realistic improvements."),
    ]),
]


def guidance(doc, text):
    p = doc.add_paragraph()
    run = p.add_run(f"[Guidance: {text}]")
    run.italic = True
    run.font.color.rgb = GREY
    return p


def centred(doc, text, size=12, bold=False, space_after=6):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(space_after)
    r = p.add_run(text)
    r.bold = bold
    r.font.size = Pt(size)
    return p


def page_break(doc):
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def add_toc(doc):
    """A real Word TOC field; Word fills it on 'Update field'."""
    p = doc.add_paragraph()
    run = p.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-2" \\h \\z \\u'
    sep = OxmlElement("w:fldChar")
    sep.set(qn("w:fldCharType"), "separate")
    txt = OxmlElement("w:t")
    txt.text = "Right-click here and choose 'Update Field' to build the table of contents."
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    for el in (begin, instr, sep, txt, end):
        run._r.append(el)


def make_docx(path: Path):
    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)

    # Cover page
    centred(doc, "A PROJECT REPORT ON", 14, True, 18)
    centred(doc, "[PROJECT TITLE]", 20, True, 24)
    centred(doc, "Submitted in partial fulfilment of the requirements for the award of the degree of", 12)
    centred(doc, "[Bachelor of Engineering / Technology] in [Branch]", 13, True, 24)
    centred(doc, "Submitted by", 12)
    for i in range(1, 4):
        centred(doc, f"[Student name {i}]  ([Roll number])", 12, False, 2)
    centred(doc, "", 12)
    centred(doc, "Under the guidance of", 12)
    centred(doc, "[Guide name, designation]", 12, True, 24)
    centred(doc, "[College logo]", 11)
    centred(doc, "Department of [Branch]", 13, True, 2)
    centred(doc, "[College name, City]", 13, True, 2)
    centred(doc, "[University name]", 12, False, 2)
    centred(doc, "[Academic year 20XX–20XX]", 12)
    page_break(doc)

    # Certificate
    centred(doc, "CERTIFICATE", 16, True, 18)
    doc.add_paragraph(
        "This is to certify that the project report entitled \"[Project title]\" submitted by [student names] "
        "is a record of bonafide work carried out by them under my guidance, in partial fulfilment of the "
        "requirements for the award of the degree of [degree] in [branch] of [university] during the academic "
        "year [20XX–20XX]."
    )
    guidance(doc, "Use the exact certificate wording your college provides.")
    doc.add_paragraph("\n\n[Guide name]\t\t\t\t\t[Head of Department]\nProject Guide\t\t\t\t\tDepartment of [Branch]")
    doc.add_paragraph("\n[External examiner]\t\t\t\t[Principal]")
    page_break(doc)

    # Acknowledgement
    centred(doc, "ACKNOWLEDGEMENT", 16, True, 18)
    guidance(doc, "Half a page. Thank your guide, head of department, principal, lab staff, family and friends who helped. Keep it sincere and specific.")
    page_break(doc)

    # Abstract
    centred(doc, "ABSTRACT", 16, True, 18)
    guidance(doc, "One paragraph of 150–250 words: the problem, your approach, the main components or methods, and the key result. Write it last. Add 4–6 keywords below it.")
    doc.add_paragraph("Keywords: [keyword 1], [keyword 2], [keyword 3]")
    page_break(doc)

    # Index
    centred(doc, "TABLE OF CONTENTS", 16, True, 18)
    add_toc(doc)
    doc.add_paragraph()
    centred(doc, "LIST OF FIGURES", 14, True, 6)
    guidance(doc, "Insert captions (References → Insert Caption) on every figure, then References → Insert Table of Figures.")
    centred(doc, "LIST OF TABLES", 14, True, 6)
    guidance(doc, "Same as above for tables. Add a list of abbreviations if you use many (IoT, MQTT, ADC…).")

    # Chapters
    for title, sections in CHAPTERS:
        doc.add_section(WD_SECTION.NEW_PAGE)
        doc.add_heading(title, level=1)
        for sub, text in sections:
            doc.add_heading(sub, level=2)
            guidance(doc, text)

    doc.add_section(WD_SECTION.NEW_PAGE)
    doc.add_heading("References", level=1)
    guidance(doc, "Use one style throughout (IEEE is common). Number references in the order they are cited.")
    doc.add_paragraph("[1] A. Author and B. Author, \"Title of paper,\" Journal Name, vol. X, no. Y, pp. 1–10, Year.")
    doc.add_paragraph("[2] Manufacturer, \"Component datasheet title,\" Year. [Online]. Available: URL (accessed: date).")

    doc.add_section(WD_SECTION.NEW_PAGE)
    doc.add_heading("Appendix", level=1)
    doc.add_heading("A. Source code", level=2)
    guidance(doc, "Full, commented source code, or a link to your repository.")
    doc.add_heading("B. Bill of materials", level=2)
    table = doc.add_table(rows=2, cols=5)
    table.style = "Table Grid"
    for i, h in enumerate(["Sr.", "Component", "Specification", "Qty", "Cost (₹)"]):
        table.rows[0].cells[i].text = h
    doc.add_heading("C. Datasheet extracts and extra photos", level=2)
    guidance(doc, "Only the pages you refer to in the report.")

    doc.core_properties.title = "Project report template"
    doc.core_properties.author = "HandMadeProjects"
    doc.save(path)


# ---------------------------------------------------------------- PPTX

SLIDES = [
    ("Problem statement", ["What problem are you solving, and for whom?", "Why does it matter? One fact or example.", "One sentence — no long paragraphs."]),
    ("Objectives", ["Objective 1 (measurable)", "Objective 2", "Objective 3"]),
    ("Block diagram", ["Insert your block diagram here (input → processing → output).", "Explain it out loud; keep text on the slide minimal."]),
    ("Components / tools used", ["Component — why it was chosen", "Component — why it was chosen", "Software / tools and versions"]),
    ("Working", ["Step-by-step operation, or the flowchart", "Add a photo of your build or a circuit diagram"]),
    ("Results", ["Readings table, graph or screenshots", "Measured accuracy / performance", "Compare with your objectives"]),
    ("Applications & advantages", ["Where it can be used", "What it does better than alternatives"]),
    ("Limitations & future scope", ["Honest limitations", "2–3 realistic improvements"]),
    ("References", ["[1] Author, \"Title,\" Journal / website, Year.", "[2] …"]),
]


def make_pptx(path: Path):
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)

    s = prs.slides.add_slide(prs.slide_layouts[0])
    s.shapes.title.text = "[Project Title]"
    s.placeholders[1].text = (
        "[Student names and roll numbers]\nGuide: [Guide name]\n"
        "Department of [Branch], [College name]\n[Academic year]"
    )

    for title, bullets in SLIDES:
        s = prs.slides.add_slide(prs.slide_layouts[1])
        s.shapes.title.text = title
        body = s.placeholders[1].text_frame
        body.text = bullets[0]
        for b in bullets[1:]:
            body.add_paragraph().text = b
        for para in body.paragraphs:
            for run in para.runs:
                run.font.size = PPt(24)

    s = prs.slides.add_slide(prs.slide_layouts[0])
    s.shapes.title.text = "Thank you"
    s.placeholders[1].text = "Questions?"

    prs.core_properties.title = "Project presentation template"
    prs.core_properties.author = "HandMadeProjects"
    prs.save(path)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    docx_path = OUT / "project-report-template.docx"
    pptx_path = OUT / "project-presentation-template.pptx"
    make_docx(docx_path)
    make_pptx(pptx_path)
    for p in (docx_path, pptx_path):
        print(f"{p.name}: {p.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()

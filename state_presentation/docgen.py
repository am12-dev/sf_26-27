"""Tiny helper layer over python-docx: blocks of ('h1'|'h2'|'h3'|'p'|'b'|'n'|'table'|'callout'|'img', ...).

Inline **bold** and *italic* are supported in every text block.
"""
import re
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

NAVY = RGBColor(0x1B, 0x2A, 0x41)
TEAL = RGBColor(0x0E, 0x7C, 0x7B)
CORAL = RGBColor(0xD1, 0x49, 0x5B)
MUTED = RGBColor(0x5A, 0x62, 0x70)


def new_document(title, subtitle):
    d = Document()
    sec = d.sections[0]
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    for side in ('left_margin', 'right_margin'):
        setattr(sec, side, Inches(1))
    sec.top_margin = sec.bottom_margin = Inches(0.9)
    st = d.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(11)
    st.element.rPr.rFonts.set(qn('w:eastAsia'), 'Calibri')
    st.paragraph_format.space_after = Pt(6)
    st.paragraph_format.line_spacing = 1.1
    for name, size, color in [('Heading 1', 18, NAVY), ('Heading 2', 14, TEAL), ('Heading 3', 12, NAVY)]:
        h = d.styles[name]; h.font.name = 'Cambria'; h.font.size = Pt(size); h.font.bold = True
        h.font.color.rgb = color
        h.element.rPr.rFonts.set(qn('w:asciiTheme'), 'majorHAnsi') if False else None
        rf = h.element.rPr.find(qn('w:rFonts'))
        if rf is None:
            rf = OxmlElement('w:rFonts'); h.element.rPr.append(rf)
        for a in ('w:ascii', 'w:hAnsi', 'w:cs'):
            rf.set(qn(a), 'Cambria')
        for a in ('w:asciiTheme', 'w:hAnsiTheme', 'w:cstheme', 'w:eastAsiaTheme'):
            if rf.get(qn(a)) is not None:
                del rf.attrib[qn(a)]
        h.paragraph_format.space_before = Pt(14 if name == 'Heading 1' else 10)
        h.paragraph_format.space_after = Pt(4)
        h.paragraph_format.keep_with_next = True
    p = d.add_paragraph(); r = p.add_run(title)
    r.font.name = 'Cambria'; r.font.size = Pt(24); r.font.bold = True; r.font.color.rgb = NAVY
    p = d.add_paragraph(); r = p.add_run(subtitle)
    r.font.size = Pt(12); r.font.color.rgb = MUTED; r.italic = True
    footer = sec.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    _page_field(footer)
    return d


def _page_field(par):
    r = par.add_run()
    for tag, txt in (('begin', None), (None, 'PAGE'), ('end', None)):
        if tag:
            e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), tag); r._r.append(e)
        else:
            e = OxmlElement('w:instrText'); e.set(qn('xml:space'), 'preserve'); e.text = txt; r._r.append(e)
    r.font.size = Pt(9); r.font.color.rgb = MUTED


TOKEN = re.compile(r'(\*\*.+?\*\*|\*[^*\s][^*]*?\*)')


def add_runs(par, text, size=None, color=None, bold=False, italic=False):
    for part in TOKEN.split(text):
        if not part:
            continue
        b, i = bold, italic
        if part.startswith('**') and part.endswith('**'):
            part, b = part[2:-2], True
        elif part.startswith('*') and part.endswith('*') and len(part) > 2:
            part, i = part[1:-1], True
        r = par.add_run(part); r.bold = b; r.italic = i
        if size: r.font.size = Pt(size)
        if color is not None: r.font.color.rgb = color


def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd'); sh.set(qn('w:val'), 'clear'); sh.set(qn('w:color'), 'auto'); sh.set(qn('w:fill'), hex_fill)
    tcPr.append(sh)


def toc(d):
    p = d.add_paragraph()
    r = p.add_run()
    for tag, txt in (('begin', None), (None, 'TOC \\o "1-2" \\h \\z \\u'), ('separate', None)):
        if tag:
            e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), tag); r._r.append(e)
        else:
            e = OxmlElement('w:instrText'); e.set(qn('xml:space'), 'preserve'); e.text = txt; r._r.append(e)
    r2 = p.add_run('Right-click here and choose "Update Field" to build the table of contents.')
    r2.italic = True; r2.font.color.rgb = MUTED
    r3 = p.add_run(); e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), 'end'); r3._r.append(e)



def _restart_numbering(d):
    """New numbering instance for 'List Number' so each numbered list starts at 1."""
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
    try:
        style = d.styles['List Number']
        numPr = style.element.pPr.numPr
        base = numPr.numId.val
        numbering = d.part.numbering_part.element
        abstract = next(n.abstractNumId.val for n in numbering.num_lst if n.numId == base)
    except Exception:
        return None
    new_id = max(n.numId for n in numbering.num_lst) + 1
    num = OxmlElement('w:num'); num.set(qn('w:numId'), str(new_id))
    a = OxmlElement('w:abstractNumId'); a.set(qn('w:val'), str(abstract)); num.append(a)
    ov = OxmlElement('w:lvlOverride'); ov.set(qn('w:ilvl'), '0')
    st = OxmlElement('w:startOverride'); st.set(qn('w:val'), '1'); ov.append(st); num.append(ov)
    numbering.append(num)
    return new_id

def render(d, blocks):
    for blk in blocks:
        kind = blk[0]
        if kind in ('h1', 'h2', 'h3'):
            d.add_heading(blk[1], level=int(kind[1]))
        elif kind == 'p':
            add_runs(d.add_paragraph(), blk[1])
        elif kind == 'b':
            for it in blk[1]:
                p = d.add_paragraph(style='List Bullet'); add_runs(p, it)
                p.paragraph_format.space_after = Pt(3)
        elif kind == 'n':
            num_id = _restart_numbering(d)
            for it in blk[1]:
                p = d.add_paragraph(style='List Number'); add_runs(p, it)
                p.paragraph_format.space_after = Pt(3)
                if num_id is not None:
                    pPr = p._p.get_or_add_pPr()
                    numPr = pPr.get_or_add_numPr()
                    numPr.get_or_add_ilvl().val = 0
                    numPr.get_or_add_numId().val = num_id
        elif kind == 'callout':
            t = d.add_table(rows=1, cols=1); t.alignment = WD_TABLE_ALIGNMENT.CENTER
            c = t.cell(0, 0); shade(c, blk[2] if len(blk) > 2 else 'E3F1F0')
            c.paragraphs[0].text = ''
            lines = blk[1] if isinstance(blk[1], list) else [blk[1]]
            for k, line in enumerate(lines):
                par = c.paragraphs[0] if k == 0 else c.add_paragraph()
                add_runs(par, line)
                par.paragraph_format.space_after = Pt(3)
            d.add_paragraph().paragraph_format.space_after = Pt(2)
        elif kind == 'table':
            rows = blk[1]
            widths = blk[2] if len(blk) > 2 else None
            t = d.add_table(rows=len(rows), cols=len(rows[0]))
            t.style = 'Table Grid'; t.alignment = WD_TABLE_ALIGNMENT.CENTER
            for i, row in enumerate(rows):
                for j, val in enumerate(row):
                    c = t.cell(i, j); c.text = ''
                    add_runs(c.paragraphs[0], str(val), size=9.5, bold=(i == 0),
                             color=RGBColor(0xFF, 0xFF, 0xFF) if i == 0 else None)
                    c.paragraphs[0].paragraph_format.space_after = Pt(0)
                    if i == 0:
                        shade(c, '1B2A41')
                    elif i % 2 == 0:
                        shade(c, 'EEF3F6')
                    if widths:
                        c.width = Inches(widths[j])
            d.add_paragraph().paragraph_format.space_after = Pt(2)
        elif kind == 'img':
            d.add_picture(blk[1], width=Inches(blk[2] if len(blk) > 2 else 6.0))
            d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
            if len(blk) > 3:
                p = d.add_paragraph(); add_runs(p, blk[3], size=9, color=MUTED, italic=True)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif kind == 'qa':
            for q, a in blk[1]:
                p = d.add_paragraph(); add_runs(p, 'Q: ' + q, bold=True, color=NAVY)
                p.paragraph_format.space_after = Pt(1); p.paragraph_format.keep_with_next = True
                p = d.add_paragraph(); add_runs(p, 'A: ' + a)
                p.paragraph_format.left_indent = Inches(0.25)
        elif kind == 'pagebreak':
            d.add_page_break()
        else:
            raise ValueError(kind)

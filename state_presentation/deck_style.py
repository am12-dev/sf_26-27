"""Shared colours, fonts and drawing helpers for the python-pptx decks in this folder."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION


HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.join(HERE, 'charts')
REPO_OUT = os.path.join(os.path.dirname(HERE), 'outputs')

def rgb(h): return RGBColor.from_string(h)
NAVY, TEAL, CORAL, AMBER = '1B2A41', '0E7C7B', 'D1495B', 'E9A23B'
INK, MUTED, TINT, TINT2, WHITE = '23262B', '5A6270', 'EEF3F6', 'E3F1F0', 'FFFFFF'
HEAD, BODY = 'Cambria', 'Calibri'

W = 13.333


# ---------------------------------------------------------------- helpers
def bg(slide, color):
    f = slide.background.fill
    f.solid(); f.fore_color.rgb = rgb(color)


def text(slide, x, y, w, h, runs, size=16, color=INK, bold=False, font=BODY,
         align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, italic=False, margin=0.05, spacing=None):
    """runs: str, or list of paragraphs; each paragraph a str or list of (text, opts) tuples."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ('left', 'right', 'top', 'bottom'):
        setattr(tf, f'margin_{side}', Inches(margin))
    paras = [runs] if isinstance(runs, str) else runs
    for i, p in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = align
        if spacing:
            para.space_after = Pt(spacing)
        segs = [(p, {})] if isinstance(p, str) else p
        for seg, o in segs:
            r = para.add_run(); r.text = seg
            f = r.font
            f.name = o.get('font', font); f.size = Pt(o.get('size', size))
            f.bold = o.get('bold', bold); f.italic = o.get('italic', italic)
            f.color.rgb = rgb(o.get('color', color))
    return tb


def bullets(slide, x, y, w, h, items, size=16, color=INK, gap=8):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = True
    for side in ('left', 'right', 'top', 'bottom'):
        setattr(tf, f'margin_{side}', Inches(0.05))
    for i, it in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        pPr = p._p.get_or_add_pPr()
        pPr.set('marL', str(Inches(0.28))); pPr.set('indent', str(-Inches(0.28)))
        bu = pPr.makeelement('{http://schemas.openxmlformats.org/drawingml/2006/main}buChar', {'char': '•'})
        pPr.append(bu)
        segs = [(it, {})] if isinstance(it, str) else it
        for seg, o in segs:
            r = p.add_run(); r.text = seg
            r.font.name = BODY; r.font.size = Pt(o.get('size', size))
            r.font.bold = o.get('bold', False); r.font.color.rgb = rgb(o.get('color', color))
    return tb


def box(slide, x, y, w, h, fill=TINT, line=None, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = rgb(fill)
    if line:
        s.line.color.rgb = rgb(line); s.line.width = Pt(1.25)
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    return s


def badge(slide, x, y, label, fill=TEAL, d=0.55, size=18):
    s = box(slide, x, y, d, d, fill=fill, shape=MSO_SHAPE.OVAL)
    tf = s.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = label
    r.font.name = HEAD; r.font.bold = True; r.font.size = Pt(size); r.font.color.rgb = rgb(WHITE)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    return s


def arrow(slide, x1, y1, x2, y2, color=MUTED, width=2.0):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = rgb(color); c.line.width = Pt(width)
    ln = c.line._get_or_add_ln()
    tail = ln.makeelement('{http://schemas.openxmlformats.org/drawingml/2006/main}tailEnd',
                          {'type': 'triangle', 'w': 'med', 'len': 'med'})
    ln.append(tail)
    return c


def title(slide, t, dark=False):
    text(slide, 0.6, 0.38, W - 1.2, 0.9, t, size=32, bold=True, font=HEAD,
         color=WHITE if dark else NAVY, anchor=MSO_ANCHOR.MIDDLE, margin=0)


def footer(slide, n, source=None, dark=False):
    c = 'AEB6C2' if dark else '8A929C'
    if source:
        text(slide, 0.6, 7.0, 10.8, 0.32, source, size=10, color=c, margin=0, anchor=MSO_ANCHOR.MIDDLE)
    text(slide, W - 1.4, 7.0, 0.8, 0.32, str(n), size=11, color=c, align=PP_ALIGN.RIGHT,
         margin=0, anchor=MSO_ANCHOR.MIDDLE)


def stat(slide, x, y, w, big, label, color=NAVY, big_size=48, label_size=14, h_big=0.95):
    text(slide, x, y, w, h_big, big, size=big_size, bold=True, font=HEAD, color=color, margin=0,
         anchor=MSO_ANCHOR.BOTTOM)
    text(slide, x, y + h_big + 0.05, w, 0.8, label, size=label_size, color=MUTED, margin=0)


def style_chart(chart, size=12):
    chart.font.name = BODY; chart.font.size = Pt(size); chart.font.color.rgb = rgb(INK)
    chart.has_legend = False


def tscale(slide, x, y, w, h=0.42, dark=False, labels=True, short=False):
    """T-score scale strip: the deck's recurring motif."""
    segs = [(0.40, TEAL, 'Normal  T > −1.0'), (0.38, AMBER, 'Low bone mass  −2.5 < T ≤ −1.0'),
            (0.22, CORAL, 'Osteoporosis  T ≤ −2.5')]
    if short:
        segs = [(0.40, TEAL, 'Normal'), (0.38, AMBER, 'Low bone mass'), (0.22, CORAL, 'Osteoporosis')]
    cx = x
    order = [segs[2], segs[1], segs[0]]           # left = lowest bone density
    for frac, col, lab in order:
        sw = w * frac
        s = box(slide, cx, y, sw, h, fill=col, shape=MSO_SHAPE.RECTANGLE)
        if labels:
            tf = s.text_frame; tf.margin_left = Inches(0.08)
            p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
            r = p.add_run(); r.text = lab
            r.font.name = BODY; r.font.size = Pt(12); r.font.bold = True; r.font.color.rgb = rgb(WHITE)
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        cx += sw

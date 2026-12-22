"""Build the state science-fair deck (16:9) with python-pptx.

Run:  python make_charts.py && python build_deck.py
Every number is taken from outputs/*.csv of the current run (see slide_content.py).
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION

from slide_content import SLIDES

HERE = os.path.dirname(os.path.abspath(__file__))
CH = os.path.join(HERE, 'charts')
REPO_OUT = os.path.join(os.path.dirname(HERE), 'outputs')

def rgb(h): return RGBColor.from_string(h)
NAVY, TEAL, CORAL, AMBER = '1B2A41', '0E7C7B', 'D1495B', 'E9A23B'
INK, MUTED, TINT, TINT2, WHITE = '23262B', '5A6270', 'EEF3F6', 'E3F1F0', 'FFFFFF'
HEAD, BODY = 'Cambria', 'Calibri'

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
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


def notes(slide, i=None):
    """Speaker notes for the slide just made. Indexed by the running slide count, so
    inserting a slide only needs a matching entry in SLIDES (the final assert checks)."""
    s = SLIDES[n - 1]
    body = s['script']
    if s.get('read'):
        body += '\n\nHOW TO READ THIS SLIDE\n' + '\n'.join('\u2022 ' + r for r in s['read'])
    slide.notes_slide.notes_text_frame.text = body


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


n = 0
def new(dark=False):
    global n
    n += 1
    s = prs.slides.add_slide(BLANK)
    bg(s, NAVY if dark else WHITE)
    return s


# ================================================================ 1. title
s = new(dark=True)
text(s, 0.8, 0.9, 11.5, 0.5, 'STATE SCIENCE & ENGINEERING FAIR  ·  [CATEGORY]', size=14, bold=True,
     color='8FD3CF', margin=0)
text(s, 0.8, 1.5, 11.6, 2.2, 'Can an Ordinary Doctor\u2019s Visit Flag Low Bone Density Without a Scan?',
     size=44, bold=True, font=HEAD, color=WHITE, margin=0)
text(s, 0.8, 3.75, 11.2, 1.0,
     'Machine learning on NHANES data from 2,820 postmenopausal women of all races aged 50\u201365, benchmarked against the OST formula',
     size=20, color='D5DCE6', margin=0)
tscale(s, 0.8, 5.05, 11.7, 0.5)
text(s, 0.8, 6.05, 8, 0.8, [[('[Student name]', {'bold': True, 'color': WHITE, 'size': 18})],
                            [('[School]  ·  [City, State]', {'color': 'AEB6C2', 'size': 14})]],
     margin=0)
notes(s, 0)

# ================================================================ 2. problem
s = new(); title(s, 'A silent disease and a screening gap')
cards = [
    ('Silent', 'No symptoms until a bone breaks \u2014 often the hip, wrist or spine after a minor fall', CORAL),
    ('65', 'Age at which routine DXA bone-density screening starts in the U.S.', NAVY),
    ('0.63\u20130.66', 'Accuracy (AUC) of USPSTF-cited risk tools in women aged 50\u201364 \u2014 where 0.5 is a coin flip', TEAL),
]
for i, (big, lab, col) in enumerate(cards):
    x = 0.6 + i * 4.1
    box(s, x, 1.65, 3.8, 3.35, fill=TINT)
    text(s, x + 0.35, 1.95, 3.2, 1.2, big, size=50, bold=True, font=HEAD, color=col, margin=0,
         anchor=MSO_ANCHOR.BOTTOM)
    text(s, x + 0.35, 3.3, 3.15, 1.6, lab, size=16, color=INK, margin=0)
box(s, 0.6, 5.35, 12.1, 1.35, fill=NAVY)
text(s, 0.95, 5.45, 11.4, 1.15,
     [[('The 2025 USPSTF guideline ', {'bold': True, 'color': WHITE}),
       ('asks doctors to use a risk assessment before ordering DXA for postmenopausal women under 65. '
        'Primary care needs a better way to pick out those women from information it already has.',
        {'color': 'D5DCE6'})]],
     size=17, anchor=MSO_ANCHOR.MIDDLE, margin=0)
footer(s, n, 'Sources: USPSTF, JAMA 2025;333:498\u2013508 \u00b7 Zheng et al., JAMA Netw Open 2025;8:e250626 (Women\u2019s Health Initiative, ages 50\u201364)')
notes(s, 1)

# ================================================================ 3. question
s = new(); title(s, 'Research question and hypothesis')
rows = [('Q', 'Question', 'Can machine-learning models, using only information available at a primary-care visit, '
                          'identify postmenopausal women aged 50\u201365 with low bone density?', NAVY),
        ('H', 'Hypothesis', 'A model using 15 specialist-chosen risk factors will identify low bone density more '
                            'accurately than the OST formula.', TEAL),
        ('G', 'Goal', 'A calibrated risk score and DXA referral rule a clinic could use \u2014 tested honestly.', CORAL)]
for i, (b, h, body, col) in enumerate(rows):
    y = 1.6 + i * 1.7
    badge(s, 0.65, y + 0.1, b, fill=col, d=0.7, size=22)
    text(s, 1.6, y, 5.6, 0.45, h, size=20, bold=True, color=col, margin=0)
    text(s, 1.6, y + 0.45, 5.6, 1.15, body, size=16, margin=0)
box(s, 7.75, 1.6, 4.95, 4.95, fill=TINT)
text(s, 8.1, 1.85, 4.3, 0.45, 'THE BAR TO CLEAR', size=13, bold=True, color=MUTED, margin=0)
text(s, 8.1, 2.3, 4.3, 0.6, 'OST score', size=24, bold=True, font=HEAD, color=NAVY, margin=0)
text(s, 8.1, 2.95, 4.3, 0.9, '0.2 \u00d7 (weight kg \u2212 age)', size=28, bold=True, color=TEAL, margin=0)
text(s, 8.1, 3.9, 4.3, 1.4, [[('Example: ', {'bold': True}), ('age 55, 60 kg \u2192 OST = 1.0', {})],
                            [('Lower score = higher risk.', {})]], size=15, margin=0, spacing=6)
text(s, 8.1, 5.25, 4.3, 1.2, 'Cited by the USPSTF. Needs only a scale and a birthdate, so any new model must beat it to be worth using.',
     size=14, color=MUTED, margin=0, italic=True)
footer(s, n)
notes(s, 2)

# ================================================================ 4. NHANES
s = new(); title(s, 'Data: a national survey with real bone scans')
stat(s, 0.6, 1.45, 4.2, '56,769', 'people in five NHANES survey cycles (CDC), 2005 \u2013 March 2020', color=NAVY, big_size=54)
items = [('Interview', 'health history, medicines, lifestyle, family history'),
         ('Physical exam', 'weight and height measured in a mobile clinic'),
         ('Hip DXA scan', 'the \u201canswer key\u201d \u2014 measured bone density')]
for i, (h, b) in enumerate(items):
    y = 3.35 + i * 1.08
    badge(s, 0.65, y + 0.05, str(i + 1), fill=[NAVY, TEAL, CORAL][i])
    text(s, 1.4, y, 3.9, 0.4, h, size=18, bold=True, margin=0)
    text(s, 1.4, y + 0.4, 3.9, 0.6, b, size=14, color=MUTED, margin=0)
# timeline
box(s, 5.8, 1.55, 6.9, 4.95, fill=TINT)
text(s, 6.15, 1.75, 6.3, 0.4, 'SURVEY CYCLES WITH HIP DXA', size=13, bold=True, color=MUTED, margin=0)
cyc = [('2005\u201306', '337'), ('2007\u201308', '539'), ('2009\u201310', '525'), ('2013\u201314', '547'), ('2017\u2013Mar 2020', '872')]
ly = 2.95
line = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(6.5), Inches(ly + 0.3), Inches(12.0), Inches(ly + 0.3))
line.line.color.rgb = rgb('B8BEC6'); line.line.width = Pt(2.5)
for i, (c, k) in enumerate(cyc):
    cx = 6.5 + i * 1.375
    badge(s, cx - 0.3, ly, '', fill=TEAL if i < 4 else CORAL, d=0.6)
    text(s, cx - 0.65, ly + 0.75, 1.3, 0.7, c, size=13, bold=True, align=PP_ALIGN.CENTER, margin=0)
    text(s, cx - 0.65, ly + 1.35, 1.3, 0.4, f'{k} women', size=12, color=MUTED, align=PP_ALIGN.CENTER, margin=0)
text(s, 6.15, 5.0, 6.3, 1.4,
     [[('Why not 2017\u201318 separately? ', {'bold': True, 'color': CORAL}),
       ('The CDC folded it into the 2017\u20132020 files under new ID numbers. Loading both counts the same women twice '
        '(more on slide 12).', {})]], size=14, margin=0)
footer(s, n, 'Final analysis cohort shown per cycle. Source: CDC National Health and Nutrition Examination Survey (public, de-identified).')
notes(s, 3)

# ================================================================ 5. NEW data mapping
s = new(); title(s, 'From raw NHANES files to one analysis table')
steps = [('1', 'Download', '14 survey files \u00d7 5 cycles = 70 public CSVs (e.g. DEMO_D, P_OSQ)', NAVY),
         ('2', 'Keep', '77 named columns, listed in the code \u2014 never \u201ctake everything\u201d', TEAL),
         ('3', 'Decode', '1 = Yes, 2 = No; refused / don\u2019t know \u2192 missing; impossible values blanked', CORAL),
         ('4', 'Join and stack', 'Link the files by person ID (SEQN), then stack the 5 cycles: 56,769 rows', AMBER),
         ('5', 'Derive', 'Build the 15 predictors and the T-score; an allow-list keeps scan data out of inputs', NAVY)]
for i, (b, h, body, col) in enumerate(steps):
    x = 0.6 + i * 2.47
    box(s, x, 1.45, 2.22, 1.85, fill=TINT)
    badge(s, x + 0.18, 1.6, b, fill=col, d=0.48, size=16)
    text(s, x + 0.78, 1.6, 1.4, 0.48, h, size=16, bold=True, color=col, margin=0, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 0.18, 2.17, 1.92, 1.1, body, size=13, margin=0)
    if i < 4:
        arrow(s, x + 2.24, 2.37, x + 2.45, 2.37, color=MUTED, width=2)
rows_m = [('NHANES file \u00b7 code', 'What it records', 'Becomes in my table'),
          ('DEMO \u00b7 RIDAGEYR, INDFMPIR', 'Age; family income \u00f7 poverty line', 'Age; income-to-poverty ratio'),
          ('BMX \u00b7 BMXWT, BMXBMI', 'Weight and BMI measured in the exam van', 'Weight; BMI'),
          ('RHQ \u00b7 RHQ060, RHQ540', 'Age at last period; ever took estrogen', 'Years since menopause = age \u2212 RHQ060; estrogen'),
          ('OSQ \u00b7 OSQ010A/B/C, 130, 150, 170/200', 'Broke hip / spine / wrist; steroids; family history; parent\u2019s hip', 'Prior fracture (any of 3); steroids; family history; parental hip fracture'),
          ('DIQ010 \u00b7 SMQ020 \u00b7 ALQ101/111/130', 'Diabetes; 100+ cigarettes ever; drinks per day', 'Diabetes; ever smoked; alcohol none / <3 / 3+'),
          ('DPQ010\u2013090 \u00b7 SLD012 / SLD010H', 'Nine mood questions; hours of sleep', 'PHQ-9 score (sum, \u2265 5 answered); sleep hours'),
          ('DXXFEM \u00b7 DXXNKBMD, DXXOFBMD', 'Femoral-neck and total-hip bone density', 'T-score \u2192 answer key only, never an input')]
tb = s.shapes.add_table(len(rows_m), 3, Inches(0.6), Inches(3.55), Inches(12.1), Inches(3.3)).table
for j, wv in enumerate([3.55, 4.05, 4.5]):
    tb.columns[j].width = Inches(wv)
for i, r in enumerate(rows_m):
    tb.rows[i].height = Inches(0.4)
    for j, v in enumerate(r):
        cell = tb.cell(i, j); cell.text = v
        cell.margin_top = cell.margin_bottom = Inches(0.03)
        cell.fill.solid()
        last = i == len(rows_m) - 1
        cell.fill.fore_color.rgb = rgb(NAVY if i == 0 else ('FBE3E6' if last else (TINT if i % 2 else WHITE)))
        p = cell.text_frame.paragraphs[0]
        for rr in p.runs:
            rr.font.name = BODY; rr.font.size = Pt(13)
            rr.font.bold = (i == 0 or j == 2)
            rr.font.color.rgb = rgb(WHITE if i == 0 else (CORAL if last and j == 2 else INK))
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
footer(s, n, 'Each question has its own missing-value codes: 99 means \u201crefused\u201d for one question but is a real answer (99 minutes) for another, so codes were set per variable.')
notes(s)

# ================================================================ 5. cohort funnel
s = new(); title(s, 'Who was studied: 2,820 women of all races')
cd = CategoryChartData()
cats = ['NHANES respondents', 'Female', 'Aged 50\u201365', 'Hip DXA available', 'Postmenopausal']
vals = [56769, 28644, 4317, 3318, 2820]
cd.categories = cats[::-1]
cd.add_series('n', vals[::-1])
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.5), Inches(1.4), Inches(8.0), Inches(5.4), cd)
ch = gf.chart; style_chart(ch, 14); ch.has_title = False
pl = ch.plots[0]; pl.gap_width = 45
pl.has_data_labels = True
dl = pl.data_labels; dl.number_format = '#,##0'; dl.number_format_is_linked = False
dl.position = XL_LABEL_POSITION.OUTSIDE_END; dl.font.size = Pt(14); dl.font.bold = True
ser = pl.series[0]
for i in range(len(vals)):
    pt = ser.points[i]; pt.format.fill.solid()
    pt.format.fill.fore_color.rgb = rgb(CORAL if i == 0 else ('9FB3C8' if i > 2 else NAVY))
ser.format.fill.solid(); ser.format.fill.fore_color.rgb = rgb(NAVY)
for i in range(len(vals)):
    pt = ser.points[i]; pt.format.fill.solid()
    pt.format.fill.fore_color.rgb = rgb(TEAL if i == 0 else NAVY)
va = ch.value_axis; va.visible = False; va.has_major_gridlines = False; va.maximum_scale = 70000
ca = ch.category_axis; ca.tick_labels.font.size = Pt(14); ca.format.line.fill.background()
box(s, 8.9, 1.6, 3.8, 2.3, fill=TINT)
text(s, 9.2, 1.75, 3.3, 0.4, 'EXCLUDED AT THE LAST STEP', size=12, bold=True, color=MUTED, margin=0)
text(s, 9.2, 2.15, 3.3, 1.7, [[('357 ', {'bold': True, 'size': 22, 'color': CORAL}), ('still having periods', {})],
                             [('141 ', {'bold': True, 'size': 22, 'color': CORAL}), ('menopause status unknown', {})]],
     size=15, margin=0, spacing=6)
box(s, 8.9, 4.15, 3.8, 2.55, fill=TINT2)
text(s, 9.2, 4.3, 3.3, 2.3,
     [[('Who they are', {'bold': True, 'color': TEAL})],
      [('NH White 1,111 \u00b7 NH Black 660 \u00b7 Mexican American 441 \u00b7 Other Hispanic 315 \u00b7 Other / multiracial 293', {})],
      [('Ages 50\u201365 = the screening gap. Still-cycling women have denser bone and would make the task too easy.', {'size': 13, 'color': MUTED})]],
     size=14, margin=0, spacing=4)
footer(s, n)
notes(s, 4)

# ================================================================ 6. T-score
s = new(); title(s, 'What the models predict: the T-score from the hip scan')
box(s, 0.6, 1.5, 6.1, 2.3, fill=TINT)
text(s, 0.9, 1.65, 5.5, 0.4, 'T-SCORE', size=12, bold=True, color=MUTED, margin=0)
text(s, 0.9, 2.05, 5.6, 0.8, 'T = (her bone density \u2212 young-adult mean) \u00f7 young-adult SD', size=19, bold=True, color=NAVY, margin=0)
text(s, 0.9, 2.95, 5.6, 0.8, 'Lower of femoral neck and total hip (WHO rule). Example: 0.700 g/cm\u00b2 at the femoral neck \u2192 (0.700 \u2212 0.858) \u00f7 0.120 = \u22121.32',
     size=14, color=INK, margin=0)
tscale(s, 0.6, 4.1, 6.1, 0.55, short=True)
targets = [('T \u2264 \u22121.0', 'Osteopenia or worse', '1,453 women (52%)', 'Main target: early detection', AMBER),
           ('T \u2264 \u22122.5', 'Osteoporosis', '156 women (5.5%)', 'Treatment-level target', CORAL)]
for i, (t1, t2, t3, t4, col) in enumerate(targets):
    x = 0.6 + i * 3.1
    box(s, x, 4.95, 2.95, 1.85, fill=WHITE, line=col)
    text(s, x + 0.2, 5.02, 2.6, 0.5, t1, size=20, bold=True, color=col, margin=0)
    text(s, x + 0.2, 5.5, 2.6, 1.3, [[(t2, {'bold': True})], [(t3, {})], [(t4, {'color': MUTED, 'size': 13})]],
         size=15, margin=0)
cd = CategoryChartData()
cd.categories = ['Normal', 'Low bone mass', 'Osteoporosis']
cd.add_series('Women', (1367, 1297, 156))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(7.1), Inches(1.6), Inches(5.6), Inches(4.6), cd)
ch = gf.chart; style_chart(ch, 14)
ch.has_title = True; ch.chart_title.text_frame.text = 'Women in each group (n = 2,820)'
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(15)
ch.chart_title.text_frame.paragraphs[0].runs[0].font.bold = True
pl = ch.plots[0]; pl.gap_width = 60; pl.has_data_labels = True
pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END; pl.data_labels.font.size = Pt(16); pl.data_labels.font.bold = True
for i, col in enumerate([TEAL, AMBER, CORAL]):
    pt = pl.series[0].points[i]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = rgb(col)
ch.value_axis.visible = False; ch.value_axis.has_major_gridlines = False
ch.category_axis.format.line.color.rgb = rgb('B8BEC6')
text(s, 7.1, 6.3, 5.6, 0.5, 'The models never see the scan \u2014 it is only used to grade their answers.',
     size=14, italic=True, color=TEAL, margin=0, align=PP_ALIGN.CENTER)
footer(s, n, 'One reference for every race, as ISCD recommends in the U.S.: NHANES III young White women (Looker 1998). Femoral neck 0.858 / SD 0.120; total hip 0.942 / 0.122.')
notes(s, 5)

# ================================================================ 7. predictors
s = new(); title(s, 'Fifteen predictors a doctor can collect at a visit')
doms = [('Demographic', 'Age \u00b7 income-to-poverty ratio'),
        ('Body size (measured)', 'Weight \u00b7 BMI'),
        ('Reproductive', 'Years since menopause \u00b7 ever used estrogen'),
        ('Medical history', 'Diabetes \u00b7 prior fracture \u00b7 oral steroids'),
        ('Family history', 'Parent broke a hip \u00b7 family history of osteoporosis'),
        ('Lifestyle', 'Ever smoked \u00b7 alcohol (none / <3 / 3+ per day)'),
        ('Mood and sleep', 'PHQ-9 depression score \u00b7 sleep hours')]
cols = [NAVY, TEAL, CORAL, NAVY, TEAL, CORAL, NAVY]
for i, (h, b) in enumerate(doms):
    r, c = divmod(i, 4)
    x = 0.6 + c * 3.1; y = 1.6 + r * 2.35
    box(s, x, y, 2.85, 2.05, fill=TINT)
    badge(s, x + 0.25, y + 0.25, str(i + 1), fill=cols[i], d=0.5, size=16)
    text(s, x + 0.25, y + 0.85, 2.4, 0.4, h, size=16, bold=True, margin=0)
    text(s, x + 0.25, y + 1.25, 2.45, 0.8, b, size=14, color=MUTED, margin=0)
x = 0.6 + 3 * 3.1; y = 1.6 + 2.35
box(s, x, y, 2.85, 2.05, fill=NAVY)
text(s, x + 0.25, y + 0.2, 2.4, 1.7, [[('No imaging.', {'bold': True, 'size': 20, 'color': WHITE})],
                                     [('No blood tests.', {'bold': True, 'size': 20, 'color': WHITE})],
                                     [('List fixed with an osteoporosis specialist before any model was trained.', {'size': 13, 'color': 'D5DCE6'})]],
     margin=0, spacing=4)
footer(s, n, 'All scan-derived values are blocked by an allow-list. How missing answers were handled: next slide.')
notes(s, 6)

# ================================================================ 9. NEW missing values
s = new(); title(s, 'Handling missing answers without losing women')
miss = [('Alcohol', 14.6), ('Income', 10.0), ('Parent broke hip', 5.6), ('Family history', 4.9),
        ('Years since menopause', 2.3), ('Estrogen', 0.7), ('Steroids', 0.6), ('Sleep', 0.5),
        ('Weight \u00b7 BMI \u00b7 PHQ-9', 0.2), ('Fracture \u00b7 diabetes', 0.1), ('Age \u00b7 smoking', 0.0)]
cd = CategoryChartData()
cd.categories = [m for m, _ in miss][::-1]
cd.add_series('% missing', [v for _, v in miss][::-1])
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.45), Inches(1.4), Inches(5.6), Inches(5.0), cd)
ch = gf.chart; style_chart(ch, 12)
ch.has_title = True; ch.chart_title.text_frame.text = '% of the 2,820 women missing each answer'
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(15); ch.chart_title.text_frame.paragraphs[0].runs[0].font.bold = True
pl = ch.plots[0]; pl.gap_width = 40; pl.has_data_labels = True
pl.data_labels.number_format = '0.0"%"'; pl.data_labels.number_format_is_linked = False
pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END; pl.data_labels.font.size = Pt(12)
for i, (_, v) in enumerate(miss[::-1]):
    pt = pl.series[0].points[i]; pt.format.fill.solid()
    pt.format.fill.fore_color.rgb = rgb(CORAL if v >= 10 else NAVY)
va = ch.value_axis; va.minimum_scale = 0; va.maximum_scale = 18; va.visible = False; va.has_major_gridlines = False
ch.category_axis.tick_labels.font.size = Pt(12); ch.category_axis.format.line.color.rgb = rgb('B8BEC6')
text(s, 0.6, 6.42, 5.4, 0.45, '3.4% of all answers were missing; 69% of women had none missing.', size=13, italic=True, color=MUTED, margin=0, align=PP_ALIGN.CENTER)
mv = [('1', 'Recode first', 'Refused, don\u2019t know and impossible values become blank, question by question.', NAVY),
      ('2', 'Real zeros are not missing', '925 non-drinkers left \u201cdrinks per day\u201d blank. Their true answer is 0, so it was set to 0, not guessed.', TEAL),
      ('3', 'Fill with the median, fairly', 'Learned from the training women only, inside every cross-validation fold, so test women never shape the fill-in values.', CORAL),
      ('4', 'Keep everyone', 'Women with a gap had more osteoporosis (8.0% vs 4.4%). Dropping them would lose 45% of osteoporosis cases.', AMBER)]
for i, (b, h, body, col) in enumerate(mv):
    y = 1.45 + i * 1.02
    badge(s, 6.4, y + 0.05, b, fill=col, d=0.46, size=15)
    text(s, 7.05, y, 5.65, 0.36, h, size=16, bold=True, color=col, margin=0)
    text(s, 7.05, y + 0.36, 5.65, 0.64, body, size=13, margin=0)
box(s, 6.4, 5.6, 6.3, 1.25, fill=NAVY)
text(s, 6.65, 5.63, 5.9, 1.2,
     [[('Check: ', {'bold': True, 'color': 'F6C97A'}),
       ('complete-case only (1,937 women) gave AUC 0.750 vs 0.756 with filling, so filling did not create the result. ', {'color': WHITE}),
       ('Physical activity (missing for all of 2005\u201306) was never filled in \u2014 tested only as an add-on.', {'color': 'D5DCE6', 'size': 13})]],
     size=14, margin=0, anchor=MSO_ANCHOR.MIDDLE)
footer(s, n, 'Median imputation inside a scikit-learn pipeline. Complete-case check: logistic regression, 5-fold CV, osteopenia or worse (OST 0.752 on the same 1,937 women).')
notes(s)

# ================================================================ 8. models
s = new(); title(s, 'Eight models compared on the same women')
steps = [('Fill missing values', 'median'), ('Put on one scale', 'standardise'), ('Fit the model', 'learned from training data only')]
for i, (h, b) in enumerate(steps):
    x = 0.6 + i * 4.15
    box(s, x, 1.5, 3.65, 1.05, fill=NAVY)
    text(s, x + 0.2, 1.55, 3.3, 0.95, [[(h, {'bold': True, 'size': 17, 'color': WHITE})], [(b, {'size': 13, 'color': 'C9D3E0'})]],
         margin=0, anchor=MSO_ANCHOR.MIDDLE)
    if i < 2:
        arrow(s, x + 3.7, 2.02, x + 4.1, 2.02, color=NAVY, width=2.5)
groups = [
    ('5 classifiers', 'predict yes / no', TEAL, [
        ('Logistic regression', 'weighted sum of risk factors \u2192 probability'),
        ('Elastic-net logistic', 'same, but can switch weak factors off'),
        ('Random forest', 'average of 500 decision trees'),
        ('LightGBM \u00b7 XGBoost', 'small trees, each fixing the last one\u2019s errors')]),
    ('3 regressors', 'predict T-score', CORAL, [
        ('Ridge regression', 'linear prediction of T-score'),
        ('Random-forest regressor', 'tree average of T-score'),
        ('LightGBM regressor', 'boosted trees on T-score')]),
]
for i, (h, sub, col, ms) in enumerate(groups):
    x = 0.6 + i * 4.15
    box(s, x, 2.85, 3.95 if i == 0 else 3.65, 3.95, fill=TINT)
    text(s, x + 0.25, 2.98, 3.5, 0.45, [[(h, {'bold': True, 'color': col, 'size': 20}), ('   ' + sub, {'color': MUTED, 'size': 13})]], margin=0)
    for j, (mh, mb) in enumerate(ms):
        yy = 3.55 + j * 0.8
        text(s, x + 0.25, yy, 3.55, 0.8, [[(mh, {'bold': True, 'size': 15})], [(mb, {'size': 13, 'color': MUTED})]], margin=0)
x = 0.6 + 2 * 4.15
box(s, x, 2.85, 3.65, 3.95, fill=NAVY)
text(s, x + 0.25, 3.0, 3.2, 3.7,
     [[('Benchmarks', {'bold': True, 'size': 20, 'color': 'F2B5BE'})],
      [('OST formula', {'bold': True, 'size': 17, 'color': WHITE})],
      [('0.2 \u00d7 (weight \u2212 age)', {'size': 14, 'color': 'D5DCE6'})],
      [('Weight alone', {'bold': True, 'size': 17, 'color': WHITE})],
      [('one number from a scale', {'size': 14, 'color': 'D5DCE6'})],
      [('Rare outcome handled with balanced class weights; boosted trees kept shallow (depth 2) to stop memorising.', {'size': 13, 'color': 'AEB6C2'})]],
     margin=0, spacing=5)
footer(s, n, 'Python 3.12 \u00b7 scikit-learn \u00b7 LightGBM \u00b7 XGBoost \u00b7 random seed 42, so the whole run reproduces exactly')
notes(s, 7)

# ================================================================ 9. validation
s = new(); title(s, 'Testing it honestly: four layers of validation')
lay = [('1', '5-fold cross-validation', 'Train on 4/5 of women, test on the other 1/5, rotate. Every woman is scored by a model that never saw her.', NAVY),
       ('2', 'Nested cross-validation', 'The \u201cpick the best of 8\u201d step happens inside the training data only, so the winner can\u2019t be chosen by peeking at the test.', TEAL),
       ('3', 'Bootstrap vs OST', 'Resample the women 1,000 times to get a 95% confidence interval for model \u2212 OST.', CORAL),
       ('4', 'Temporal validation', 'Train on 2005\u20132014, test once on 2017\u20132020 \u2014 newer women the model never saw.', AMBER)]
for i, (b, h, body, col) in enumerate(lay):
    x = 0.6 + i * 3.1
    box(s, x, 1.55, 2.85, 3.3, fill=TINT)
    badge(s, x + 0.25, 1.8, b, fill=col, d=0.6)
    text(s, x + 0.25, 2.55, 2.45, 0.75, h, size=17, bold=True, margin=0)
    text(s, x + 0.25, 3.25, 2.45, 1.55, body, size=14, color=INK, margin=0)
# AUC strip
box(s, 0.6, 5.15, 12.1, 1.6, fill=NAVY)
text(s, 0.95, 5.25, 4.0, 1.4, [[('The score: AUC', {'bold': True, 'size': 20, 'color': WHITE})],
                              [('Chance the model ranks a woman with low bone density above one without it.', {'size': 14, 'color': 'D5DCE6'})]],
     margin=0, anchor=MSO_ANCHOR.MIDDLE)
sx, sw = 5.4, 6.9
bar = box(s, sx, 5.72, sw, 0.18, fill='4A5A73', shape=MSO_SHAPE.RECTANGLE)
for v, lab in [(0.5, '0.5\ncoin flip'), (0.75, '0.75\nmy models'), (1.0, '1.0\nperfect')]:
    px = sx + (v - 0.5) / 0.5 * sw
    badge(s, px - 0.13, 5.68, '', fill=CORAL if v == 0.75 else 'C9D3E0', d=0.26)
    text(s, px - 0.75, 5.97, 1.5, 0.7, lab, size=12, color=WHITE, align=PP_ALIGN.CENTER, margin=0, bold=(v == 0.75))
footer(s, n, 'Sample-size check (Riley et al., 2020): osteopenia target 85 events per predictor (ample); osteoporosis 9.75 (just under the 10 guideline).')
notes(s, 8)

# ================================================================ 10. integrity
s = new(); title(s, 'A data-integrity check that changed my answer')
story = [('Too good to be true', 'An early model scored AUC \u2248 0.83 and beat OST by a wide margin.', CORAL),
         ('The cause', '176 women appeared twice under different IDs, because the CDC re-released 2017\u201318 inside the 2017\u20132020 files.', NAVY),
         ('Why it inflates', 'One copy lands in training, the twin in testing \u2014 the model is graded on women it already memorised.', NAVY),
         ('The fix', 'Match on a physical fingerprint (2 bone densities, weight, height, age), remove duplicates, and stop the program if any reappear.', TEAL)]
for i, (h, b, col) in enumerate(story):
    y = 1.5 + i * 1.3
    badge(s, 0.6, y + 0.05, str(i + 1), fill=col, d=0.5, size=16)
    text(s, 1.3, y, 4.9, 0.4, h, size=17, bold=True, color=col, margin=0)
    text(s, 1.3, y + 0.38, 4.9, 0.9, b, size=14, margin=0)
cd = CategoryChartData()
cd.categories = ['A. With duplicates', 'B. + postmenopausal', 'C. Duplicates removed', 'D. Final cohort']
cd.add_series('Best model AUC', (0.836, 0.831, 0.763, 0.755))
cd.add_series('OST AUC', (0.747, 0.733, 0.753, 0.739))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(6.5), Inches(1.45), Inches(6.3), Inches(4.4), cd)
ch = gf.chart; style_chart(ch, 12)
ch.has_legend = True; ch.legend.include_in_layout = False
from pptx.enum.chart import XL_LEGEND_POSITION
ch.legend.position = XL_LEGEND_POSITION.TOP; ch.legend.font.size = Pt(13)
pl = ch.plots[0]; pl.gap_width = 55; pl.overlap = -5; pl.has_data_labels = True
pl.data_labels.number_format = '0.000'; pl.data_labels.number_format_is_linked = False
pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END; pl.data_labels.font.size = Pt(12)
for ser, col in zip(pl.series, [CORAL, 'A7B0BC']):
    ser.format.fill.solid(); ser.format.fill.fore_color.rgb = rgb(col)
va = ch.value_axis; va.minimum_scale = 0.6; va.maximum_scale = 0.9; va.visible = False
va.has_major_gridlines = False
ch.category_axis.tick_labels.font.size = Pt(12)
box(s, 6.6, 6.0, 6.1, 0.85, fill=TINT2)
text(s, 6.85, 6.02, 5.7, 0.8, [[('\u22120.073 AUC ', {'bold': True, 'color': CORAL, 'size': 20}),
                               ('from removing duplicates alone. The earlier result was withdrawn.', {'size': 14})]],
     margin=0, anchor=MSO_ANCHOR.MIDDLE)
footer(s, n, 'Chart: the original White-only cohort, where the problem was found. The all-races cohort passes the same fingerprint check (0 duplicates).')
notes(s, 9)

# ================================================================ 11. results
s = new(); title(s, 'Results: how accurate were the models?')
for i, (big, lab, ost, col) in enumerate([('0.757', 'Osteopenia or worse (T \u2264 \u22121.0)', '0.751', AMBER),
                                          ('0.822', 'Osteoporosis (T \u2264 \u22122.5)', '0.800', CORAL)]):
    y = 1.5 + i * 2.65
    box(s, 0.6, y, 4.6, 2.4, fill=TINT)
    text(s, 0.9, y + 0.15, 4.0, 0.35, 'NESTED-CV AUC', size=12, bold=True, color=MUTED, margin=0)
    text(s, 0.9, y + 0.45, 4.0, 0.95, big, size=54, bold=True, font=HEAD, color=col, margin=0, anchor=MSO_ANCHOR.BOTTOM)
    text(s, 0.9, y + 1.45, 4.0, 0.9, [[(lab, {'bold': True, 'size': 15})], [(f'OST on the same women: {ost}', {'size': 14, 'color': MUTED})]], margin=0)
cd = CategoryChartData()
mods = [('Random forest', 0.742), ('RF \u2192 T', 0.748), ('XGBoost', 0.751), ('LightGBM', 0.754),
        ('LightGBM \u2192 T', 0.756), ('Elastic net', 0.756), ('Logistic regression', 0.756), ('Ridge \u2192 T', 0.758)]
cd.categories = ['OST formula'] + [m for m, _ in mods]
cd.add_series('AUC', [0.751] + [v for _, v in mods])
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(5.6), Inches(1.4), Inches(7.2), Inches(5.0), cd)
ch = gf.chart; style_chart(ch, 13)
ch.has_title = True; ch.chart_title.text_frame.text = 'Osteopenia or worse: all 8 models (5-fold CV)'
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(15); ch.chart_title.text_frame.paragraphs[0].runs[0].font.bold = True
pl = ch.plots[0]; pl.gap_width = 40; pl.has_data_labels = True
pl.data_labels.number_format = '0.000'; pl.data_labels.number_format_is_linked = False
pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END; pl.data_labels.font.size = Pt(12)
for i in range(len(mods) + 1):
    pt = pl.series[0].points[i]; pt.format.fill.solid()
    nm = 'OST' if i == 0 else mods[i - 1][0]
    pt.format.fill.fore_color.rgb = rgb('A7B0BC' if i == 0 else (TEAL if nm in ('Elastic net', 'Logistic regression') else NAVY))
va = ch.value_axis; va.minimum_scale = 0.70; va.maximum_scale = 0.77; va.visible = False; va.has_major_gridlines = False
text(s, 5.6, 6.45, 7.2, 0.45, 'Teal = logistic regression family. All eight fall within 0.02 of each other.', size=13, color=MUTED, margin=0, italic=True)
footer(s, n, 'Nested CV = model choice made inside each training fold (5 outer \u00d7 3 inner). Chart: 5-fold CV, same folds for all eight. 2,820 women, 1,453 / 156 cases.')
notes(s, 10)

# ================================================================ 12. vs OST
s = new(); title(s, 'The model beats OST for osteoporosis')
s.shapes.add_picture(os.path.join(CH, 'delta_vs_ost.png'), Inches(0.5), Inches(1.45), width=Inches(7.8))
box(s, 8.65, 1.6, 4.05, 5.15, fill=NAVY)
text(s, 8.95, 1.8, 3.5, 4.8,
     [[('Verdict', {'bold': True, 'size': 14, 'color': '8FD3CF'})],
      [('Beats OST for osteoporosis', {'bold': True, 'size': 26, 'color': WHITE, 'font': HEAD})],
      [('Osteoporosis: ', {'bold': True, 'size': 15, 'color': '8FD3CF'}), ('+0.021 over OST (95% CI +0.008 to +0.035).', {'size': 15, 'color': 'D5DCE6'})],
      [('Osteopenia or worse: ', {'bold': True, 'size': 15, 'color': 'F2B5BE'}), ('comparable to OST (+0.007; interval crosses zero).', {'size': 15, 'color': 'D5DCE6'})],
      [('Beats weight alone for both.', {'bold': True, 'size': 15, 'color': 'F6C97A'})],
      [('Hypothesis supported for osteoporosis. The gain is in the range published studies report (+0.02 to +0.05).', {'size': 14, 'color': 'D5DCE6'})]],
     margin=0, spacing=9)
footer(s, n, 'Paired stratified bootstrap, 1,000 resamples; teal = 95% interval clears zero. One-sided p vs OST: 0.044 (osteopenia+, but CI touches 0), <0.001 (osteoporosis).')
notes(s, 11)


# ================================================================ 13. per group
s = new(); title(s, 'Does it work for every group?')
import csv
with open(os.path.join(REPO_OUT, 'all_races', 'auc_by_race.csv'), newline='') as fh:
    g = [r for r in csv.DictReader(fh) if r['Variant'].startswith('A') and 'Osteopenia' in r['Target']]
order = ['NH White', 'NH Black', 'Mexican American', 'Other Hispanic', 'Other/Multiracial']
g = sorted(g, key=lambda r: order.index(r['Group']))
cd = CategoryChartData()
cd.categories = [f"{r['Group'].replace('Other/Multiracial', 'Other / multi')}\n(n = {int(r['n']):,})" for r in g]
cd.add_series('Model (no race)', [float(r['Model AUC (pooled OOF)']) for r in g])
cd.add_series('OST', [float(r['OST AUC']) for r in g])
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.5), Inches(1.4), Inches(7.9), Inches(5.0), cd)
ch = gf.chart; style_chart(ch, 12)
ch.has_title = True; ch.chart_title.text_frame.text = 'Osteopenia or worse: AUC within each group'
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(15); ch.chart_title.text_frame.paragraphs[0].runs[0].font.bold = True
ch.has_legend = True; ch.legend.include_in_layout = False
from pptx.enum.chart import XL_LEGEND_POSITION as _LP
ch.legend.position = _LP.TOP; ch.legend.font.size = Pt(13)
pl = ch.plots[0]; pl.gap_width = 60; pl.overlap = -5; pl.has_data_labels = True
pl.data_labels.number_format = '0.00'; pl.data_labels.number_format_is_linked = False
pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END; pl.data_labels.font.size = Pt(12)
for ser, col in zip(pl.series, [TEAL, 'A7B0BC']):
    ser.format.fill.solid(); ser.format.fill.fore_color.rgb = rgb(col)
va = ch.value_axis; va.minimum_scale = 0.6; va.maximum_scale = 0.82; va.visible = False; va.has_major_gridlines = False
ch.category_axis.tick_labels.font.size = Pt(12)
text(s, 0.6, 6.45, 7.8, 0.45, 'One model trained on everyone; within 0.03 of OST in every group.', size=13, italic=True, color=MUTED, margin=0, align=PP_ALIGN.CENTER)
box(s, 8.75, 1.6, 3.95, 2.55, fill=TINT)
text(s, 9.05, 1.7, 3.4, 2.4, [[('Bone density differs by group', {'bold': True, 'size': 17, 'color': TEAL})],
                             [('Black women: 31% osteopenia+, mean T \u22120.44. Other / multiracial (incl. Asian): 70%, mean T \u22121.42.', {'size': 14})]],
     margin=0, spacing=6)
box(s, 8.75, 4.35, 3.95, 2.45, fill=NAVY)
text(s, 9.05, 4.42, 3.4, 2.3, [[('Adding race as an input', {'bold': True, 'size': 16, 'color': 'F6C97A'})],
                              [('0.768 vs OST 0.751 for osteopenia+ (+0.017), no change for osteoporosis. Race in clinical tools is debated, so my headline model leaves it out.', {'size': 13, 'color': 'D5DCE6'})]],
     margin=0, spacing=5)
footer(s, n, 'Group AUCs come from the pooled model\u2019s out-of-fold scores. Osteoporosis cases per group are only 16\u201376, so group results for that target are unreliable.')
notes(s, 12)

# ================================================================ 14. drivers
s = new(); title(s, 'What drives risk: body weight dominates')
s.shapes.add_picture(os.path.join(CH, 'forest.png'), Inches(0.45), Inches(1.35), height=Inches(5.55))
x0 = 7.45
box(s, x0, 1.5, 5.25, 1.75, fill=TINT)
text(s, x0 + 0.3, 1.6, 4.7, 1.6, [[('0.47', {'bold': True, 'size': 40, 'color': TEAL, 'font': HEAD}),
                                   ('  odds per +10 kg', {'size': 16, 'bold': True})],
                                  [('Each extra 10 kg of weight roughly halves the odds of low bone density.', {'size': 14, 'color': MUTED})]],
     margin=0)
box(s, x0, 3.45, 5.25, 1.75, fill=TINT)
text(s, x0 + 0.3, 3.55, 4.7, 1.6, [[('0.758 \u2192 0.590', {'bold': True, 'size': 34, 'color': CORAL, 'font': HEAD})],
                                  [('AUC when weight and BMI are removed together. Next biggest block, history and family: only 0.008.', {'size': 14, 'color': MUTED})]],
     margin=0)
box(s, x0, 5.4, 5.25, 1.45, fill=NAVY)
text(s, x0 + 0.3, 5.45, 4.7, 1.35, [[('Age + weight alone: 0.750', {'bold': True, 'size': 20, 'color': WHITE})],
                                   [('about OST\u2019s 0.751 \u2014 the other 13 add +0.008 (CI \u22120.000 to +0.015)', {'size': 14, 'color': 'D5DCE6'})]],
     margin=0, anchor=MSO_ANCHOR.MIDDLE)
footer(s, n, 'Adjusted odds ratios, logistic regression, 500 bootstrap refits; colored = 95% CI excludes 1. BMI above 1 is a leftover: it is 93% correlated with weight, which absorbs the effect.')
notes(s, 13)

# ================================================================ 17. calibration
s = new(); title(s, 'Can a clinic trust the predicted risk?')
s.shapes.add_picture(os.path.join(REPO_OUT, 'calibration_curve.png'), Inches(0.5), Inches(1.35), height=Inches(5.0))
text(s, 0.6, 6.38, 5.4, 0.5, 'Each dot = one tenth of the women, grouped by predicted risk. On the dashed line = predicted matches reality.',
     size=12, italic=True, color=MUTED, margin=0)
box(s, 6.25, 1.45, 6.45, 1.3, fill=TINT)
text(s, 6.5, 1.5, 6.0, 1.2,
     [[('What \u201ccalibrated\u201d means: ', {'bold': True, 'color': TEAL}),
       ('if the model says 40% for 100 women, about 40 of them should really have low bone density. '
        'AUC checks the order of the women; calibration checks the numbers themselves.', {})]],
     size=14, margin=0, anchor=MSO_ANCHOR.MIDDLE)
rows_c = [('Model said', 'Women', 'Average said', 'Really had it'),
          ('Under 30%', '489', '23%', '21%'),
          ('30\u201350%', '835', '40%', '40%'),
          ('50\u201370%', '829', '60%', '58%'),
          ('70% or more', '667', '79%', '81%')]
tb = s.shapes.add_table(len(rows_c), 4, Inches(6.25), Inches(2.95), Inches(6.45), Inches(2.0)).table
for j, wv in enumerate([1.85, 1.2, 1.7, 1.7]):
    tb.columns[j].width = Inches(wv)
for i, r in enumerate(rows_c):
    for j, v in enumerate(r):
        cell = tb.cell(i, j); cell.text = v
        cell.fill.solid(); cell.fill.fore_color.rgb = rgb(NAVY if i == 0 else (TINT if i % 2 else WHITE))
        p = cell.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER if j else PP_ALIGN.LEFT
        for rr in p.runs:
            rr.font.name = BODY; rr.font.size = Pt(14)
            rr.font.bold = (i == 0 or j == 3); rr.font.color.rgb = rgb(WHITE if i == 0 else (TEAL if j == 3 else INK))
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
for i, (big, lab) in enumerate([('0.205', 'Brier score\n(0.250 = guess the average)'),
                                ('51.9%', 'average predicted\n(51.5% really had it)'),
                                ('1.01', 'slope on newer years\n(1.00 = perfect)')]):
    x = 6.25 + i * 2.2
    box(s, x, 5.2, 2.05, 1.65, fill=NAVY)
    text(s, x + 0.15, 5.25, 1.75, 0.7, big, size=28, bold=True, font=HEAD, color=WHITE, margin=0, anchor=MSO_ANCHOR.BOTTOM, align=PP_ALIGN.CENTER)
    text(s, x + 0.1, 5.98, 1.85, 0.85, lab, size=12, color='D5DCE6', margin=0, align=PP_ALIGN.CENTER)
footer(s, n, 'Sigmoid-calibrated random forest (AUC 0.745), out-of-fold predictions, osteopenia or worse. Newer years: trained 2005\u20132014, tested 2017\u20132020 (logistic regression).')
notes(s)

# ================================================================ 18. referral rule
s = new(); title(s, 'Turning risk into a scan-referral rule')
rows_t = [('Refer if risk \u2265', 'Scans', 'Osteopenia+ found', 'Osteoporosis found', 'Scans that find a case', 'Scans avoided'),
          ('50%', '1,496', '1,019 (70%)', '136 of 156', '68%', '1,324 (47%)'),
          ('40%', '1,906', '1,196 (82%)', '146 of 156', '63%', '914 (32%)'),
          ('35%', '2,137', '1,294 (89%)', '151 of 156', '61%', '683 (24%)'),
          ('30%', '2,331', '1,350 (93%)', '154 of 156', '58%', '489 (17%)'),
          ('Scan everyone', '2,820', '1,453 (100%)', '156 of 156', '52%', '0')]
tb = s.shapes.add_table(len(rows_t), 6, Inches(0.6), Inches(1.5), Inches(12.1), Inches(3.3)).table
for j, wv in enumerate([1.9, 1.3, 2.25, 2.25, 2.3, 2.1]):
    tb.columns[j].width = Inches(wv)
for i, r in enumerate(rows_t):
    for j, v in enumerate(r):
        cell = tb.cell(i, j); cell.text = v
        cell.fill.solid()
        cell.fill.fore_color.rgb = rgb(NAVY if i == 0 else (TINT2 if i == 3 else (TINT if i % 2 else WHITE)))
        p = cell.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER if j else PP_ALIGN.LEFT
        for rr in p.runs:
            rr.font.name = BODY; rr.font.size = Pt(15 if i else 14)
            rr.font.bold = (i == 0 or i == 3); rr.font.color.rgb = rgb(WHITE if i == 0 else INK)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
cards = [('At 35%', 'Finds 9 in 10 women with osteopenia or worse and 151 of 156 with osteoporosis, while skipping 1 in 4 scans.', TEAL),
         ('Only half can be scanned?', 'Scanning the model\u2019s top half finds 991 cases; picking a random half finds about 727 \u2014 36% more.', CORAL),
         ('The clinic chooses', 'A lower threshold misses fewer women but saves fewer scans. The table puts that trade-off in numbers a doctor and patient can understand.', NAVY)]
for i, (h, b, col) in enumerate(cards):
    x = 0.6 + i * 4.1
    box(s, x, 5.1, 3.85, 1.75, fill=TINT if i < 2 else NAVY)
    text(s, x + 0.25, 5.17, 3.4, 0.4, h, size=17, bold=True, color=col if i < 2 else 'F6C97A', margin=0)
    text(s, x + 0.25, 5.57, 3.4, 1.25, b, size=13, color=INK if i < 2 else 'E3E8EF', margin=0)
footer(s, n, 'Calibrated random forest, out-of-fold, 2,820 women (1,453 osteopenia+, 156 osteoporosis). \u201cScans that find a case\u201d = positive predictive value. Thresholds should be re-checked locally.')
notes(s)

# ================================================================ 15. temporal
s = new(); title(s, 'Does it hold up over time?')
box(s, 0.6, 1.55, 2.7, 1.5, fill=NAVY)
text(s, 0.8, 1.6, 2.3, 1.4, [[('TRAIN', {'bold': True, 'size': 13, 'color': '8FD3CF'})], [('2005\u20132014', {'bold': True, 'size': 20, 'color': WHITE})],
                            [('1,948 women', {'size': 14, 'color': 'D5DCE6'})]], margin=0, anchor=MSO_ANCHOR.MIDDLE)
arrow(s, 3.4, 2.3, 4.0, 2.3, color=NAVY, width=3)
box(s, 4.1, 1.55, 2.7, 1.5, fill=CORAL)
text(s, 4.3, 1.6, 2.3, 1.4, [[('TEST ONCE', {'bold': True, 'size': 13, 'color': 'FFE3E7'})], [('2017\u20132020', {'bold': True, 'size': 20, 'color': WHITE})],
                            [('872 women', {'size': 14, 'color': 'FFE3E7'})]], margin=0, anchor=MSO_ANCHOR.MIDDLE)
stat(s, 0.6, 3.25, 3.0, '0.733', 'test AUC, osteopenia+\n(OST 0.753 on the same women)', color=AMBER, big_size=44, h_big=0.8)
stat(s, 3.8, 3.25, 3.0, '0.805', 'test AUC, osteoporosis\n(OST 0.782 on the same women)', color=CORAL, big_size=44, h_big=0.8)
box(s, 0.6, 5.15, 6.2, 1.65, fill=TINT)
text(s, 0.85, 5.2, 5.8, 1.55, [[('Probabilities held up; the OST gap did not. ', {'bold': True, 'color': NAVY}),
                              ('Calibration slope 1.01 (ideal = 1); predicted 50% vs observed 53%. But for osteopenia+ the model chosen on '
                               'old years trailed OST (\u22120.020); plain logistic regression tied it (0.762).', {})]],
     size=14, margin=0, anchor=MSO_ANCHOR.MIDDLE)
cd = CategoryChartData()
cd.categories = ['2005\u201306', '2007\u201308', '2009\u201310', '2013\u201314', '2017\u201320']
cd.add_series('Osteopenia or worse, %', (48.1, 49.0, 50.7, 54.5, 53.1))
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(7.2), Inches(1.45), Inches(5.6), Inches(5.0), cd)
ch = gf.chart; style_chart(ch, 13)
ch.has_title = True; ch.chart_title.text_frame.text = 'Osteopenia-or-worse rate by survey cycle'
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(15); ch.chart_title.text_frame.paragraphs[0].runs[0].font.bold = True
pl = ch.plots[0]; pl.gap_width = 55; pl.has_data_labels = True
pl.data_labels.number_format = '0"%"'; pl.data_labels.number_format_is_linked = False
pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END; pl.data_labels.font.size = Pt(14); pl.data_labels.font.bold = True
for i in range(5):
    pt = pl.series[0].points[i]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = rgb(CORAL if i == 4 else NAVY)
va = ch.value_axis; va.minimum_scale = 35; va.maximum_scale = 60; va.visible = False; va.has_major_gridlines = False
text(s, 7.2, 6.45, 5.6, 0.45, 'Rose from 48% to about 54%. Cause not yet known.', size=13, italic=True, color=MUTED, margin=0, align=PP_ALIGN.CENTER)
footer(s, n, 'Model chosen on training cycles only. Vs OST on the test cycle: \u22120.020 [\u22120.035, \u22120.004] (OST better) and +0.024 [\u22120.006, +0.051] (not separable).')
notes(s, 15)

# ================================================================ 16. arms
s = new(); title(s, 'Adding more information barely helped')
s.shapes.add_picture(os.path.join(CH, 'arms.png'), Inches(0.5), Inches(1.45), width=Inches(7.9))
box(s, 8.75, 1.6, 3.95, 2.45, fill=TINT)
text(s, 9.05, 1.7, 3.4, 2.3, [[('Written down before testing', {'bold': True, 'size': 18, 'color': TEAL})],
                             [('Seven extra variables, each compared to the base model on exactly the same women.', {'size': 15})]],
     margin=0, spacing=6)
box(s, 8.75, 4.3, 3.95, 2.45, fill=NAVY)
text(s, 9.05, 4.4, 3.4, 2.3, [[('+0.004', {'bold': True, 'size': 40, 'color': WHITE, 'font': HEAD})],
                             [('largest gain: physical activity, just detectable. The other five changed nothing.', {'size': 15, 'color': 'D5DCE6'})]],
     margin=0)
footer(s, n, 'Sensitivity checks also unchanged: diabetes recoded (0.758 / 0.757), femoral-neck-only outcome (0.753), total-hip-only outcome (0.769).')
notes(s, 16)

# ================================================================ 17. conclusions
s = new(dark=True); title(s, 'Conclusions', dark=True)
con = [('Works for all races', 'Using only visit information, the model identified low bone density in 2,820 women of all races (AUC 0.757 / 0.822), with trustworthy probabilities.', '8FD3CF'),
       ('Beats OST for osteoporosis', 'AUC 0.822 vs 0.800 for the guideline tool (+0.021); comparable to OST for osteopenia or worse. Hypothesis supported for osteoporosis.', 'F2B5BE'),
       ('Weight and age', 'Body weight and age carry almost all the signal. A scale and a birthdate get a doctor most of the way.', 'F6C97A'),
       ('Audit the data', 'A hidden duplicate-record problem inflated accuracy by 0.07. Checking my own data changed the answer.', '8FD3CF')]
for i, (h, b, col) in enumerate(con):
    r, c = divmod(i, 2)
    x = 0.6 + c * 6.15; y = 1.55 + r * 2.65
    box(s, x, y, 5.9, 2.4, fill='26385A')
    badge(s, x + 0.3, y + 0.3, str(i + 1), fill=TEAL if col == '8FD3CF' else (CORAL if col == 'F2B5BE' else AMBER), d=0.6)
    text(s, x + 1.1, y + 0.3, 4.6, 0.6, h, size=22, bold=True, color=col, margin=0, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 1.1, y + 0.95, 4.55, 1.4, b, size=15, color='E3E8EF', margin=0)
footer(s, n, dark=True)
notes(s, 17)

# ================================================================ 18. limitations
s = new(); title(s, 'Limitations')
lim = [('No external validation', 'Tested over time within NHANES, not yet in a clinic'),
       ('Few osteoporosis cases', '156: 9.75 events per predictor, just under 10; 16\u201376 per race group'),
       ('Broad race groups', '\u201cOther / multiracial\u201d mixes Asian and multiracial women; ages 50\u201365 only'),
       ('No survey weights', 'Describes this sample, not the whole U.S.'),
       ('Snapshot in time', 'Predicts current bone density, not future fracture'),
       ('Hip only', 'Spine DXA not available in all cycles'),
       ('Self-reported inputs', 'Prior fracture, steroids and menopause timing may be misremembered'),
       ('Survey \u2260 clinic', 'Answers in a real visit may differ; falls history not available')]
for i, (h, b) in enumerate(lim):
    r, c = divmod(i, 4)
    x = 0.6 + c * 3.1; y = 1.6 + r * 2.6
    box(s, x, y, 2.85, 2.3, fill=TINT)
    badge(s, x + 0.25, y + 0.25, '!', fill=CORAL if i < 2 else NAVY, d=0.5, size=18)
    text(s, x + 0.25, y + 0.85, 2.45, 0.65, h, size=16, bold=True, margin=0)
    text(s, x + 0.25, y + 1.45, 2.45, 0.85, b, size=13, color=MUTED, margin=0)
footer(s, n)
notes(s, 18)

# ================================================================ 19. next steps
s = new(); title(s, 'Next steps')
nx = [('Validate', TEAL, ['Test in an outside clinical population (expect AUC to drop ~0.03\u20130.06)',
                          'Find out why prevalence rose over time',
                          'Formal equivalence test vs OST and other tools']),
      ('Broaden', CORAL, ['Calibrate and check each race group separately',
                          'Ages 50\u201379',
                          'New predictors: height loss, falls, bone-affecting medicines']),
      ('Build', NAVY, ['Turn the logistic model into a point score or nomogram',
                       'Open-source web calculator',
                       'Pilot in a primary-care clinic'])]
for i, (h, col, its) in enumerate(nx):
    x = 0.6 + i * 4.15
    box(s, x, 1.55, 3.8, 3.3, fill=TINT)
    badge(s, x + 0.3, 1.8, str(i + 1), fill=col, d=0.55)
    text(s, x + 1.05, 1.8, 2.6, 0.55, h, size=22, bold=True, color=col, margin=0, anchor=MSO_ANCHOR.MIDDLE)
    bullets(s, x + 0.3, 2.55, 3.35, 2.3, its, size=14, gap=6)
box(s, 0.6, 5.1, 12.1, 1.7, fill=NAVY)
text(s, 0.95, 5.15, 11.4, 1.6,
     [[('Open question: should race be an input? ', {'bold': True, 'color': 'F6C97A'})],
      [('With race, the model edges further ahead of OST for osteopenia+ (0.768 vs 0.751), because average bone density differs by group. '
        'But race is a social category and race-adjusted formulas are being withdrawn elsewhere in medicine \u2014 so I would test alternatives first.', {'color': 'E3E8EF'})]],
     size=15, margin=0, anchor=MSO_ANCHOR.MIDDLE, spacing=4)
footer(s, n)
notes(s, 19)

# ================================================================ 20. thanks / refs
s = new(dark=True); title(s, 'Thank you', dark=True)
text(s, 0.6, 1.4, 5.4, 2.8,
     [[('Acknowledgements', {'bold': True, 'size': 18, 'color': '8FD3CF'})],
      [('[Specialist name], osteoporosis specialist \u2014 variable selection and clinical rulings', {})],
      [('[Mentor / teacher names]', {})],
      [('CDC National Center for Health Statistics \u2014 NHANES public data', {})]],
     size=15, color='E3E8EF', margin=0, spacing=8)
text(s, 0.6, 4.5, 5.4, 1.2, 'Questions?', size=40, bold=True, font=HEAD, color=WHITE, margin=0)
refs = ['USPSTF. Screening for osteoporosis to prevent fractures. JAMA 2025;333:498\u2013508.',
        'Zheng HW et al. JAMA Netw Open 2025;8:e250626.',
        'Looker AC et al. Osteoporos Int 1998;8:468\u2013489.',
        'Geusens P et al. Mayo Clin Proc 2002;77:629\u2013637 (OST).',
        'Riley RD et al. BMJ 2020;368:m441.',
        'Collins GS et al. TRIPOD+AI. BMJ 2024;385:e078378.',
        'Christodoulou E et al. J Clin Epidemiol 2019;110:12\u201322.',
        'Wu Y et al. Prev Med Rep 2023;35:102378.',
        'Huang X et al. BMC Musculoskelet Disord 2026;27:77.',
        'Xu R et al. Front Public Health 2024;12:1347219.']
text(s, 6.6, 1.4, 6.2, 0.4, 'Key references', size=18, bold=True, color='8FD3CF', margin=0)
text(s, 6.6, 1.85, 6.2, 5.0, [[(r, {})] for r in refs], size=12, color='C9D3E0', margin=0, spacing=5)
footer(s, n, dark=True)
notes(s, 20)

assert n == len(SLIDES), (n, len(SLIDES))
out = os.path.join(HERE, 'State_Science_Fair_Slides.pptx')
import sys
if len(sys.argv) > 1:
    out = sys.argv[1]   # optional output path (e.g. when the default file is open in Office)
prs.save(out)
print('saved', out, n, 'slides')

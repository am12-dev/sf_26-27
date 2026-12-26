"""Build the short state-fair deck (12 slides, under 7 minutes) with python-pptx.

Run:  python build_short_deck.py [optional output path]
Same look as build_deck.py (helpers in deck_style.py). Talking points come from
short_slide_content.py and go into the speaker notes. Screenshots of the patient
web tool are in charts/web_form.png and charts/web_result.png.
"""
import csv
import os
import sys

from deck_style import *  # noqa: F401,F403  (colours, fonts, helpers)
from pptx.enum.chart import XL_LEGEND_POSITION
from short_slide_content import SHORT_SLIDES

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
n = 0


def new(dark=False):
    global n
    n += 1
    s = prs.slides.add_slide(BLANK)
    bg(s, NAVY if dark else WHITE)
    return s


def notes(slide):
    sl = SHORT_SLIDES[n - 1]
    body = f"About {sl['time']}\n" + '\n'.join(f'\u2022 {p}: {d}' for p, d in sl['points'])
    slide.notes_slide.notes_text_frame.text = body


def table(slide, rows, x, y, w, col_w, size=14, highlight=None, row_h=0.42):
    tb = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w),
                                Inches(row_h * len(rows))).table
    for j, wv in enumerate(col_w):
        tb.columns[j].width = Inches(wv)
    for i, r in enumerate(rows):
        tb.rows[i].height = Inches(row_h)
        for j, v in enumerate(r):
            cell = tb.cell(i, j); cell.text = v
            cell.fill.solid()
            cell.fill.fore_color.rgb = rgb(NAVY if i == 0 else (TINT2 if i == highlight else (TINT if i % 2 else WHITE)))
            p = cell.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER if j else PP_ALIGN.LEFT
            for rr in p.runs:
                rr.font.name = BODY; rr.font.size = Pt(size)
                rr.font.bold = (i == 0 or i == highlight)
                rr.font.color.rgb = rgb(WHITE if i == 0 else INK)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    return tb


# ================================================================ 1. title
s = new(dark=True)
text(s, 0.8, 0.9, 11.5, 0.5, 'STATE SCIENCE & ENGINEERING FAIR  \u00b7  [CATEGORY]', size=14, bold=True,
     color='8FD3CF', margin=0)
text(s, 0.8, 1.5, 11.6, 2.2, 'Can an Ordinary Doctor\u2019s Visit Flag Low Bone Density Without a Scan?',
     size=44, bold=True, font=HEAD, color=WHITE, margin=0)
text(s, 0.8, 3.75, 11.2, 1.0,
     'Machine learning on 2,820 postmenopausal women of all races aged 50\u201365, tested against the OST formula',
     size=20, color='D5DCE6', margin=0)
tscale(s, 0.8, 5.05, 11.7, 0.5)
text(s, 0.8, 6.05, 8, 0.8, [[('[Student name]', {'bold': True, 'color': WHITE, 'size': 18})],
                            [('[School]  \u00b7  [City, State]', {'color': 'AEB6C2', 'size': 14})]], margin=0)
notes(s)

# ================================================================ 2. problem
s = new(); title(s, 'A silent disease and a screening gap')
cards = [('Silent', 'No symptoms until a bone breaks, often the hip, wrist or spine after a minor fall', CORAL),
         ('65', 'Age at which routine DXA bone-density screening starts in the U.S.', NAVY),
         ('0.63\u20130.66', 'Accuracy (AUC) of current risk tools in women aged 50\u201364, where 0.5 is a coin flip', TEAL)]
for i, (big, lab, col) in enumerate(cards):
    x = 0.6 + i * 4.1
    box(s, x, 1.65, 3.8, 3.35, fill=TINT)
    text(s, x + 0.35, 1.95, 3.2, 1.2, big, size=50, bold=True, font=HEAD, color=col, margin=0, anchor=MSO_ANCHOR.BOTTOM)
    text(s, x + 0.35, 3.3, 3.15, 1.6, lab, size=17, margin=0)
box(s, 0.6, 5.35, 12.1, 1.35, fill=NAVY)
text(s, 0.95, 5.45, 11.4, 1.15,
     [[('Under 65, the doctor decides who gets a scan. ', {'bold': True, 'color': WHITE}),
       ('Primary care needs a better way to pick out those women from information it already has.', {'color': 'D5DCE6'})]],
     size=18, anchor=MSO_ANCHOR.MIDDLE, margin=0)
footer(s, n, 'Sources: USPSTF, JAMA 2025;333:498\u2013508 \u00b7 Zheng et al., JAMA Netw Open 2025;8:e250626')
notes(s)

# ================================================================ 3. question
s = new(); title(s, 'Question and hypothesis')
rows = [('Q', 'Question', 'Can machine learning, using only information from a primary-care visit, find '
                          'postmenopausal women aged 50\u201365 with low bone density?', NAVY),
        ('H', 'Hypothesis', 'A model using 15 specialist-chosen risk factors will do better than the OST formula.', TEAL)]
for i, (b, h, body, col) in enumerate(rows):
    y = 1.6 + i * 1.75
    badge(s, 0.65, y + 0.1, b, fill=col, d=0.7, size=22)
    text(s, 1.6, y, 5.6, 0.45, h, size=20, bold=True, color=col, margin=0)
    text(s, 1.6, y + 0.45, 5.6, 1.2, body, size=17, margin=0)
text(s, 0.65, 5.25, 6.6, 0.4, 'TWO TARGETS FROM THE HIP SCAN', size=13, bold=True, color=MUTED, margin=0)
for i, (t1, t2, col) in enumerate([('T \u2264 \u22121.0', 'Osteopenia or worse', AMBER),
                                   ('T \u2264 \u22122.5', 'Osteoporosis', CORAL)]):
    x = 0.65 + i * 3.3
    box(s, x, 5.7, 3.1, 1.1, fill=WHITE, line=col)
    text(s, x + 0.2, 5.75, 2.8, 1.0, [[(t1, {'bold': True, 'size': 20, 'color': col})], [(t2, {'size': 15})]], margin=0,
         anchor=MSO_ANCHOR.MIDDLE)
box(s, 7.75, 1.6, 4.95, 5.2, fill=TINT)
text(s, 8.1, 1.85, 4.3, 0.45, 'THE BAR TO CLEAR', size=13, bold=True, color=MUTED, margin=0)
text(s, 8.1, 2.3, 4.3, 0.6, 'OST score', size=26, bold=True, font=HEAD, color=NAVY, margin=0)
text(s, 8.1, 3.0, 4.3, 0.9, '0.2 \u00d7 (weight kg \u2212 age)', size=28, bold=True, color=TEAL, margin=0)
text(s, 8.1, 3.95, 4.3, 1.0, [[('Example: ', {'bold': True}), ('age 55, 60 kg \u2192 OST = 1.0', {})],
                             [('Lower score = higher risk.', {})]], size=16, margin=0, spacing=6)
text(s, 8.1, 5.25, 4.3, 1.4, 'Cited by the USPSTF. Needs only a scale and a birthdate, so a new model must beat it to be worth using.',
     size=15, color=MUTED, margin=0, italic=True)
footer(s, n)
notes(s)

# ================================================================ 4. data
s = new(); title(s, 'Data: 2,820 women with real hip scans')
cd = CategoryChartData()
cats = ['NHANES respondents', 'Female', 'Aged 50\u201365', 'Hip DXA scan', 'Postmenopausal']
vals = [56769, 28644, 4317, 3318, 2820]
cd.categories = cats[::-1]; cd.add_series('n', vals[::-1])
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.45), Inches(1.4), Inches(6.4), Inches(4.3), cd)
ch = gf.chart; style_chart(ch, 14); ch.has_title = False
pl = ch.plots[0]; pl.gap_width = 45; pl.has_data_labels = True
dl = pl.data_labels; dl.number_format = '#,##0'; dl.number_format_is_linked = False
dl.position = XL_LABEL_POSITION.OUTSIDE_END; dl.font.size = Pt(14); dl.font.bold = True
ser = pl.series[0]
for i in range(len(vals)):
    pt = ser.points[i]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = rgb(TEAL if i == 0 else NAVY)
va = ch.value_axis; va.visible = False; va.has_major_gridlines = False; va.maximum_scale = 75000
ch.category_axis.tick_labels.font.size = Pt(14); ch.category_axis.format.line.fill.background()
box(s, 0.6, 5.85, 6.1, 0.95, fill=TINT)
text(s, 0.85, 5.9, 5.7, 0.85, 'CDC national survey, five cycles 2005\u2013March 2020. All races: NH White 1,111, NH Black 660, '
     'Mexican American 441, other Hispanic 315, other / multiracial 293.', size=13, margin=0, anchor=MSO_ANCHOR.MIDDLE)
box(s, 7.15, 1.5, 5.55, 2.6, fill=TINT)
text(s, 7.45, 1.6, 5.0, 0.4, 'THE ANSWER KEY: HIP DXA T-SCORE', size=13, bold=True, color=MUTED, margin=0)
tscale(s, 7.45, 2.05, 4.95, 0.45, short=True)
for i, (big, lab, col) in enumerate([('1,453', 'osteopenia or worse (52%)', AMBER), ('156', 'osteoporosis (5.5%)', CORAL)]):
    x = 7.45 + i * 2.55
    text(s, x, 2.6, 2.4, 0.7, big, size=32, bold=True, font=HEAD, color=col, margin=0, anchor=MSO_ANCHOR.BOTTOM)
    text(s, x, 3.3, 2.4, 0.6, lab, size=14, color=INK, margin=0)
box(s, 7.15, 4.3, 5.55, 2.5, fill=NAVY)
text(s, 7.45, 4.4, 5.0, 2.3,
     [[('15 predictors from an ordinary visit', {'bold': True, 'size': 18, 'color': 'F6C97A'})],
      [('Age \u00b7 weight \u00b7 BMI \u00b7 past fracture \u00b7 family history \u00b7 years since menopause \u00b7 estrogen \u00b7 '
        'steroids \u00b7 diabetes \u00b7 smoking \u00b7 alcohol \u00b7 income \u00b7 mood \u00b7 sleep', {'size': 14, 'color': 'E3E8EF'})],
      [('No imaging, no blood tests. List fixed with a specialist before any model was trained.', {'size': 13, 'color': 'AEB6C2'})]],
     margin=0, spacing=6)
footer(s, n, 'The scan is never a model input: an allow-list blocks every scan-derived value. Missing answers filled inside each training fold.')
notes(s)

# ================================================================ 5. methods
s = new(); title(s, 'Testing it honestly')
steps = [('1', 'Eight models', 'Logistic regression, elastic net, random forest, LightGBM, XGBoost + 3 T-score models', NAVY),
         ('2', 'Nested CV', 'The model is picked inside the training data, so test women never help choose it', TEAL),
         ('3', 'Same yardstick', 'Compared with OST on the same women, with bootstrap 95% intervals', CORAL),
         ('4', 'Test over time', 'Train on 2005\u20132014, test once on 2017\u20132020', AMBER)]
for i, (b, h, body, col) in enumerate(steps):
    x = 0.6 + i * 3.1
    box(s, x, 1.5, 2.85, 2.75, fill=TINT)
    badge(s, x + 0.25, 1.7, b, fill=col, d=0.55, size=18)
    text(s, x + 0.25, 2.4, 2.4, 0.45, h, size=19, bold=True, color=col, margin=0)
    text(s, x + 0.25, 2.9, 2.4, 1.3, body, size=15, margin=0)
    if i < 3:
        arrow(s, x + 2.88, 2.875, x + 3.07, 2.875, color=MUTED, width=2)
box(s, 0.6, 4.55, 12.1, 2.25, fill=NAVY)
text(s, 0.95, 4.65, 3.0, 2.05, [[('\u22120.073', {'bold': True, 'size': 46, 'color': 'F2B5BE', 'font': HEAD})],
                               [('AUC once duplicates were removed', {'size': 14, 'color': 'D5DCE6'})]],
     margin=0, anchor=MSO_ANCHOR.MIDDLE)
text(s, 4.2, 4.65, 8.2, 2.05,
     [[('I audited my own data. ', {'bold': True, 'size': 19, 'color': 'F6C97A'})],
      [('The CDC re-released its 2017\u201318 survey inside the 2017\u20132020 files under new ID numbers. Loading both counted '
        '176 women twice, and those pairs landed in both training and test data. I removed them and added an automatic check.',
        {'size': 15, 'color': 'E3E8EF'})]], margin=0, anchor=MSO_ANCHOR.MIDDLE, spacing=4)
footer(s, n, 'Duplicate count and AUC drop are from the original White-only cohort, where the problem was found; the all-races cohort is checked and has zero.')
notes(s)

# ================================================================ 6. results
s = new(); title(s, 'Result: the model beats OST for osteoporosis')
for i, (big, lab, ost, col) in enumerate([('0.822', 'Osteoporosis', '0.800', CORAL),
                                          ('0.757', 'Osteopenia or worse', '0.751', AMBER)]):
    x = 0.6 + i * 3.05
    box(s, x, 1.45, 2.85, 1.75, fill=TINT)
    text(s, x + 0.25, 1.5, 2.4, 0.8, big, size=40, bold=True, font=HEAD, color=col, margin=0, anchor=MSO_ANCHOR.BOTTOM)
    text(s, x + 0.25, 2.35, 2.45, 0.8, [[(lab, {'bold': True})], [(f'OST {ost}', {'color': MUTED})]], size=14, margin=0)
s.shapes.add_picture(os.path.join(CH, 'delta_vs_ost.png'), Inches(0.5), Inches(3.35), height=Inches(3.55))
box(s, 7.0, 1.45, 5.7, 5.35, fill=NAVY)
text(s, 7.35, 1.65, 5.05, 5.0,
     [[('Verdict', {'bold': True, 'size': 14, 'color': '8FD3CF'})],
      [('Beats OST for osteoporosis', {'bold': True, 'size': 28, 'color': WHITE, 'font': HEAD})],
      [('Osteoporosis: ', {'bold': True, 'size': 16, 'color': '8FD3CF'}), ('+0.021 over OST (95% CI +0.008 to +0.035), entirely above zero.', {'size': 16, 'color': 'D5DCE6'})],
      [('Osteopenia or worse: ', {'bold': True, 'size': 16, 'color': 'F2B5BE'}), ('comparable to OST (+0.007; the interval crosses zero).', {'size': 16, 'color': 'D5DCE6'})],
      [('Beats weight alone for both targets.', {'bold': True, 'size': 16, 'color': 'F6C97A'})],
      [('Hypothesis supported for osteoporosis. The gain is in the range published studies report (+0.02 to +0.05).', {'size': 15, 'color': 'D5DCE6'})]],
     margin=0, spacing=10)
footer(s, n, 'Nested cross-validation AUC, 2,820 women. Chart: gain over each comparator with 95% bootstrap interval; teal dot = interval clears zero.')
notes(s)

# ================================================================ 7. drivers
s = new(); title(s, 'What drives risk: body weight')
s.shapes.add_picture(os.path.join(CH, 'forest.png'), Inches(0.45), Inches(1.35), height=Inches(5.55))
x0 = 7.45
box(s, x0, 1.5, 5.25, 1.75, fill=TINT)
text(s, x0 + 0.3, 1.6, 4.7, 1.6, [[('0.47', {'bold': True, 'size': 40, 'color': TEAL, 'font': HEAD}),
                                   ('  odds per +10 kg', {'size': 16, 'bold': True})],
                                  [('Each extra 10 kg of weight roughly halves the odds of low bone density.', {'size': 15, 'color': MUTED})]],
     margin=0)
box(s, x0, 3.45, 5.25, 1.75, fill=TINT)
text(s, x0 + 0.3, 3.55, 4.7, 1.6, [[('0.758 \u2192 0.590', {'bold': True, 'size': 34, 'color': CORAL, 'font': HEAD})],
                                  [('AUC when weight and BMI are removed together.', {'size': 15, 'color': MUTED})]],
     margin=0)
box(s, x0, 5.4, 5.25, 1.45, fill=NAVY)
text(s, x0 + 0.3, 5.45, 4.7, 1.35, [[('A scale and a birthdate', {'bold': True, 'size': 20, 'color': WHITE})],
                                   [('carry most of the signal, which is why OST is hard to beat.', {'size': 15, 'color': 'D5DCE6'})]],
     margin=0, anchor=MSO_ANCHOR.MIDDLE)
footer(s, n, 'Adjusted odds ratios, logistic regression; colored = 95% CI excludes 1. BMI above 1 is a leftover of its 93% correlation with weight.')
notes(s)

# ================================================================ 8. groups and time
s = new(); title(s, 'Does it work for everyone, and over time?')
with open(os.path.join(REPO_OUT, 'all_races', 'auc_by_race.csv'), newline='') as fh:
    g = [r for r in csv.DictReader(fh) if r['Variant'].startswith('A') and 'Osteopenia' in r['Target']]
order = ['NH White', 'NH Black', 'Mexican American', 'Other Hispanic', 'Other/Multiracial']
g = sorted(g, key=lambda r: order.index(r['Group']))
cd = CategoryChartData()
cd.categories = [f"{r['Group'].replace('Other/Multiracial', 'Other / multi')}\n(n = {int(r['n']):,})" for r in g]
cd.add_series('Model (no race input)', [float(r['Model AUC (pooled OOF)']) for r in g])
cd.add_series('OST', [float(r['OST AUC']) for r in g])
gf = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.5), Inches(1.4), Inches(7.6), Inches(5.0), cd)
ch = gf.chart; style_chart(ch, 12)
ch.has_title = True; ch.chart_title.text_frame.text = 'Osteopenia or worse: AUC within each group'
ch.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(15); ch.chart_title.text_frame.paragraphs[0].runs[0].font.bold = True
ch.has_legend = True; ch.legend.include_in_layout = False; ch.legend.position = XL_LEGEND_POSITION.TOP; ch.legend.font.size = Pt(13)
pl = ch.plots[0]; pl.gap_width = 60; pl.overlap = -5; pl.has_data_labels = True
pl.data_labels.number_format = '0.00'; pl.data_labels.number_format_is_linked = False
pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END; pl.data_labels.font.size = Pt(12)
for sr, col in zip(pl.series, [TEAL, 'A7B0BC']):
    sr.format.fill.solid(); sr.format.fill.fore_color.rgb = rgb(col)
va = ch.value_axis; va.minimum_scale = 0.6; va.maximum_scale = 0.82; va.visible = False; va.has_major_gridlines = False
text(s, 0.6, 6.45, 7.5, 0.45, 'One model, no race input: within 0.03 of OST in every group.', size=14, italic=True, color=MUTED,
     margin=0, align=PP_ALIGN.CENTER)
box(s, 8.45, 1.5, 4.25, 2.35, fill=TINT)
text(s, 8.75, 1.6, 3.7, 2.2, [[('Adding race as an input', {'bold': True, 'size': 17, 'color': TEAL})],
                             [('0.768 for osteopenia+, but race in clinical tools is debated, so my main model leaves it out.', {'size': 15})]],
     margin=0, spacing=6)
box(s, 8.45, 4.05, 4.25, 2.75, fill=NAVY)
text(s, 8.75, 4.15, 3.7, 2.6, [[('Newer years (2017\u20132020)', {'bold': True, 'size': 17, 'color': 'F6C97A'})],
                              [('Probabilities held up: slope 1.01, predicted 50% vs observed 53%.', {'size': 15, 'color': 'E3E8EF'})],
                              [('Caveat: the model picked on old years trailed OST for osteopenia+ (0.733 vs 0.753).', {'size': 14, 'color': 'D5DCE6'})]],
     margin=0, spacing=6)
footer(s, n, 'Osteoporosis cases per group are only 16\u201376, so group results for that target are not shown.')
notes(s)

# ================================================================ 9. clinic use
s = new(); title(s, 'How a clinic could use it')
for i, (big, lab, col) in enumerate([('89%', 'of women with osteopenia or worse found', TEAL),
                                     ('151 / 156', 'women with osteoporosis found', CORAL),
                                     ('1 in 4', 'scans skipped (683 of 2,820)', NAVY)]):
    x = 0.6 + i * 4.1
    box(s, x, 1.85, 3.85, 1.6, fill=TINT)
    text(s, x + 0.3, 1.85, 3.3, 0.85, big, size=38, bold=True, font=HEAD, color=col, margin=0, anchor=MSO_ANCHOR.BOTTOM)
    text(s, x + 0.3, 2.75, 3.3, 0.65, lab, size=15, margin=0)
text(s, 0.6, 1.4, 12.1, 0.4, 'IF A CLINIC REFERS EVERY WOMAN WHOSE PREDICTED RISK IS AT LEAST 35%', size=13, bold=True,
     color=MUTED, margin=0)
text(s, 0.6, 3.6, 7.6, 0.4, 'OTHER CUTOFFS: MISS FEWER WOMEN OR SAVE MORE SCANS', size=13, bold=True, color=MUTED, margin=0)
rows_t = [('Refer if risk \u2265', 'Scans', 'Osteopenia+ found', 'Osteoporosis found', 'Scans avoided'),
          ('50%', '1,496', '1,019 (70%)', '136 of 156', '1,324 (47%)'),
          ('40%', '1,906', '1,196 (82%)', '146 of 156', '914 (32%)'),
          ('35%', '2,137', '1,294 (89%)', '151 of 156', '683 (24%)'),
          ('30%', '2,331', '1,350 (93%)', '154 of 156', '489 (17%)')]
table(s, rows_t, 0.6, 4.0, 7.6, [1.6, 1.1, 1.75, 1.75, 1.4], size=14, highlight=3, row_h=0.52)
box(s, 8.6, 4.0, 4.1, 2.6, fill=NAVY)
text(s, 8.9, 4.1, 3.5, 2.6, [[('Trustworthy percentages', {'bold': True, 'size': 17, 'color': 'F6C97A'})],
                            [('When the model says 40%, about 40% of those women really have low bone density.', {'size': 15, 'color': 'E3E8EF'})],
                            [('Brier score 0.205 (guessing the average: 0.250).', {'size': 13, 'color': 'AEB6C2'})]],
     margin=0, spacing=6)
footer(s, n, 'Sigmoid-calibrated random forest (AUC 0.745), out-of-fold predictions, 2,820 women. Thresholds should be re-checked in each clinic.')
notes(s)

# ================================================================ 10. web tool
s = new(); title(s, 'From model to a tool patients can try')
for path, x, y, h, cap in [(os.path.join(CH, 'web_form.png'), 0.6, 1.45, 4.5, '1. Plain-language questions'),
                           (os.path.join(CH, 'web_result.png'), 4.85, 1.45, 4.5, '2. A clear answer and next step')]:
    pic = s.shapes.add_picture(path, Inches(x), Inches(y), height=Inches(h))
    pic.line.color.rgb = rgb('C9D1DA'); pic.line.width = Pt(1)
    text(s, x, y + h + 0.08, pic.width / 914400, 0.4, cap, size=14, bold=True, color=NAVY, margin=0)
cards = [('Same science', 'Same 15 predictors. Logistic regression, AUC 0.756; its percentages match reality.', TEAL),
         ('Private', 'One file that works offline. Nothing typed is sent or saved.', NAVY),
         ('Safeguards', 'Checks age and menopause, shows a crisis line, says it is not a diagnosis.', CORAL)]
for i, (h, b, col) in enumerate(cards):
    y = 1.45 + i * 1.55
    box(s, 10.15, y, 2.55, 1.4, fill=TINT)
    text(s, 10.3, y + 0.08, 2.3, 1.3, [[(h, {'bold': True, 'size': 15, 'color': col})], [(b, {'size': 12})]], margin=0, spacing=2)
box(s, 0.6, 6.4, 12.1, 0.5, fill='FBE3E6')
text(s, 0.85, 6.4, 11.6, 0.5, 'Prototype only: it needs clinician review and outside validation before anyone uses it for real.',
     size=14, bold=True, color=CORAL, margin=0, anchor=MSO_ANCHOR.MIDDLE)
notes(s)

# ================================================================ 11. conclusions
s = new(dark=True); title(s, 'Conclusions and next steps', dark=True)
con = [('Works for all races', 'Visit information alone identified low bone density in 2,820 women (AUC 0.757 / 0.822).', '8FD3CF', TEAL),
       ('Beats OST for osteoporosis', '0.822 vs 0.800 (+0.021). Comparable to OST for osteopenia or worse.', 'F2B5BE', CORAL),
       ('Lessons learned', 'Weight and age carry most of the signal, and checking my own data changed the answer.', 'F6C97A', AMBER)]
for i, (h, b, col, bcol) in enumerate(con):
    x = 0.6 + i * 4.1
    box(s, x, 1.5, 3.85, 2.55, fill='26385A')
    badge(s, x + 0.3, 1.75, str(i + 1), fill=bcol, d=0.55)
    text(s, x + 1.0, 1.7, 2.7, 0.65, h, size=18, bold=True, color=col, margin=0, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 0.3, 2.5, 3.3, 1.5, b, size=15, color='E3E8EF', margin=0)
for i, (h, items, col) in enumerate([
        ('Limitations', ['Not yet tested in a clinic', 'Only 156 osteoporosis cases', 'Hip scans only; survey answers, not records'], 'F2B5BE'),
        ('Next steps', ['Validate in a clinic population', 'Check calibration in each group', 'Clinician review of the patient tool'], '8FD3CF')]):
    x = 0.6 + i * 6.15
    box(s, x, 4.3, 5.9, 2.5, fill='26385A')
    text(s, x + 0.3, 4.4, 5.3, 0.5, h, size=18, bold=True, color=col, margin=0)
    bullets(s, x + 0.3, 4.95, 5.3, 1.8, items, size=15, color='E3E8EF', gap=4)
footer(s, n, dark=True)
notes(s)

# ================================================================ 12. thanks
s = new(dark=True); title(s, 'Thank you', dark=True)
text(s, 0.6, 1.5, 6.0, 2.6,
     [[('Acknowledgements', {'bold': True, 'size': 18, 'color': '8FD3CF'})],
      [('[Specialist name], osteoporosis specialist: variable selection and clinical advice', {})],
      [('[Mentor / teacher names]', {})],
      [('CDC National Center for Health Statistics: NHANES public data', {})]],
     size=16, color='E3E8EF', margin=0, spacing=8)
text(s, 0.6, 4.6, 6.0, 1.0, 'Questions?', size=44, bold=True, font=HEAD, color=WHITE, margin=0)
refs = ['USPSTF. Screening for osteoporosis to prevent fractures. JAMA 2025;333:498\u2013508.',
        'Zheng HW et al. JAMA Netw Open 2025;8:e250626.',
        'Geusens P et al. Mayo Clin Proc 2002;77:629\u2013637 (OST).',
        'Looker AC et al. Osteoporos Int 1998;8:468\u2013489.',
        'Collins GS et al. TRIPOD+AI. BMJ 2024;385:e078378.']
text(s, 7.0, 1.5, 5.8, 0.4, 'Key references', size=18, bold=True, color='8FD3CF', margin=0)
text(s, 7.0, 2.0, 5.8, 4.5, [[(r, {})] for r in refs], size=14, color='C9D3E0', margin=0, spacing=8)
footer(s, n, dark=True)
notes(s)

assert n == len(SHORT_SLIDES), (n, len(SHORT_SLIDES))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'Short_Science_Fair_Slides.pptx')
prs.save(out)
print('saved', out, n, 'slides')

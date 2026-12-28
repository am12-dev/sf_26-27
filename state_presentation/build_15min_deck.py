"""Build the 15-minute state-fair deck (18 slides, about 13.5 minutes of talk) with python-pptx.

Run:  python build_15min_deck.py [optional output path]
Same look as the other decks (helpers in deck_style.py). Talking points for each slide are in
NOTES below and go into the speaker notes.

Numbers: outputs/ of the all-races run, web_tool/model_params.json, and two extra checks on
out-of-fold predictions (T-score accuracy, head-to-head with OST at equal scan counts) that are
not in outputs/; slides using them say so in the footer.
"""
import csv
import os
import sys

from deck_style import *  # noqa: F401,F403  (colours, fonts, helpers)
from pptx.enum.chart import XL_LEGEND_POSITION

NOTES = [
    ('0:20', [('Title', 'Say your name and the title. One sentence: can a doctor flag low bone density without a scan?')]),
    ('0:40', [('Silent', 'Osteoporosis has no symptoms until a bone breaks.'),
              ('Gap', 'Routine DXA screening starts at 65; under 65 the doctor must decide who is at risk.'),
              ('Tools are weak', 'Current risk tools reach only AUC 0.63\u20130.66 in women aged 50\u201364.')]),
    ('0:40', [('Question', 'Can ML, using only visit information, find women 50\u201365 with low bone density?'),
              ('Hypothesis', 'A model with 15 specialist-chosen predictors beats OST.'),
              ('OST', '0.2 \u00d7 (weight \u2212 age); needs only a scale and a birthdate, so it is the bar to clear.'),
              ('Two targets', 'Osteopenia or worse (T \u2264 \u22121.0) and osteoporosis (T \u2264 \u22122.5).')]),
    ('0:50', [('What NHANES is', 'CDC survey: interview at home, exam in a mobile clinic, blood tests.'),
              ('How it arrives', 'Separate files (modules) per 2-year cycle, each column a code name like RHQ060.'),
              ('Coded answers', '1 = yes, 2 = no, 7/9 = refused or don\u2019t know; every file shares the person ID SEQN.'),
              ('What I used', '14 modules \u00d7 5 cycles = 70 files; the hip DXA scan is the answer key.')]),
    ('1:00', [('Five steps', 'Download, keep 77 named columns, decode answers, join on SEQN and stack, build predictors.'),
              ('Funnel', '56,769 people \u2192 female \u2192 aged 50\u201365 \u2192 hip scan \u2192 2,820 postmenopausal.'),
              ('Cycles', '337 / 539 / 525 / 547 / 872 women from the five cycles.'),
              ('Audit', 'Found 176 women counted twice (2017\u201318 sits inside the 2017\u20132020 files); removed and added an automatic check.')]),
    ('0:40', [('T-score', 'Computed once per woman from her two hip measurements; the lower one counts.'),
              ('Two labels', 'Cut at \u22121.0 and \u22122.5: 1,453 and 156 women.'),
              ('Two uses', 'Labels train the 5 classifiers; the T-score number trains the 3 regressors.'),
              ('Never an input', 'The scan is only the answer key.')]),
    ('1:00', [('Specialist', 'The 15 predictors were fixed with an osteoporosis specialist before any training.'),
              ('Visit information', 'All can be asked or measured at a visit: no imaging, no blood tests.'),
              ('Safeguards', 'Allow-list for inputs; a deny-list stops the program if a scan value slips in.'),
              ('Missing answers', '3.4% missing; filled with the median inside each training round; nobody dropped.')]),
    ('1:00', [('Same data', 'All 8 models get the same women and the same 16 columns.'),
              ('5 classifiers', 'Learn the yes/no label and give a 0\u20131 score.'),
              ('3 regressors', 'Learn the T-score itself; the prediction is flipped so higher = riskier.'),
              ('Pipeline', 'Fill gaps \u2192 rescale \u2192 model, learned inside each training round.')]),
    ('1:00', [('5-fold CV', 'Each woman is in the test group exactly once; every score comes from a model that never saw her.'),
              ('Nested CV', 'Inside each training set, all 8 models compete with 3-fold CV; the winner is then tested on the locked group.'),
              ('Why', 'Picking the best of 8 on the test data would be lucky; nested CV removes that luck.'),
              ('Then OST', 'Compared on the same women with a 1,000-resample paired bootstrap.')]),
    ('1:00', [('Osteoporosis', '0.822 vs OST 0.800, +0.021 (95% CI +0.008 to +0.035): beats OST.'),
              ('Osteopenia or worse', '0.757 vs 0.751, +0.007, interval crosses zero: not separable.'),
              ('Weight alone', 'The model beats weight alone for both targets.'),
              ('Context', 'The gain is in the range published studies report.')]),
    ('0:50', [('Close race', 'For osteopenia+ all 8 models are within 0.02 AUC.'),
              ('Winners', 'Nested CV picked a T-score regressor in 8 of 10 rounds; Ridge \u2192 T won 6.'),
              ('Why Ridge', 'It learns from every woman\u2019s real T-score, not just yes/no, and the relationships are mostly straight lines.'),
              ('Simple wins', 'Complex boosted trees did not beat simple linear models here.')]),
    ('0:45', [('Moderate accuracy', 'Predicted T-score: R\u00b2 0.30, typical error 0.7.'),
              ('Shrinkage', 'Predictions are pulled toward the average; osteoporosis women average \u22122.88 real, \u22121.58 predicted.'),
              ('Cutting fails', 'Cutting at \u22122.5 finds only 3 of 156 cases.'),
              ('Ranking works', 'Flagging the lowest 25% finds 109 of 156, which is what AUC measures.')]),
    ('0:40', [('Weight', 'Each +10 kg roughly halves the odds (0.47).'),
              ('Fracture', 'A prior fracture doubles them (2.09).'),
              ('Ablation', 'Removing weight and BMI drops AUC from 0.758 to 0.590.'),
              ('Takeaway', 'Weight and age carry most of the signal, which is why OST is hard to beat.')]),
    ('0:50', [('Same scans', 'With both tools ordering the same number of scans, the model finds 3\u20134 more osteoporosis cases.'),
              ('Osteopenia', 'About the same as OST.'),
              ('At 35%', 'Scan 75 of 100 women, find 89% of osteopenia+ and 152 of 156 osteoporosis.'),
              ('Patient E', 'Average weight with a prior fracture: OST misses her, the model says 64%.')]),
    ('0:40', [('No race input', 'Within 0.03 of OST in every group.'),
              ('With race', '0.768 for osteopenia+, but race in clinical tools is debated.'),
              ('Newer years', 'Probabilities held (slope 1.01); the model picked on old years trailed OST for osteopenia+.')]),
    ('0:35', [('Questions', 'Patients answer plain-language questions.'),
              ('Answer', 'A percentage and a next step; talk to a doctor from 35%.'),
              ('Private', 'One offline file, nothing sent.'),
              ('Prototype', 'Needs clinician review and outside validation.')]),
    ('0:45', [('Works', 'Visit information alone identifies low bone density in 2,820 women of all races.'),
              ('Beats OST for osteoporosis', 'Comparable for osteopenia or worse.'),
              ('Lessons', 'Simple models, honest testing and auditing my own data mattered most.'),
              ('Next', 'Clinic validation, calibration by group, clinician review of the tool.')]),
    ('0:15', [('Thanks', 'Thank the specialist and mentors; invite questions.')]),
]

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
n = 0


def new(dark=False):
    global n
    n += 1
    s = prs.slides.add_slide(BLANK)
    bg(s, NAVY if dark else WHITE)
    t, pts = NOTES[n - 1]
    s.notes_slide.notes_text_frame.text = f'About {t}\n' + '\n'.join(f'\u2022 {p}: {d}' for p, d in pts)
    return s


def table(slide, rows, x, y, w, col_w, size=14, highlight=None, row_h=0.42, bold_cols=()):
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
            cell.margin_left = cell.margin_right = Inches(0.08)
            p = cell.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER if j else PP_ALIGN.LEFT
            for rr in p.runs:
                rr.font.name = BODY; rr.font.size = Pt(size)
                rr.font.bold = (i == 0 or i == highlight or (i > 0 and j in bold_cols))
                rr.font.color.rgb = rgb(WHITE if i == 0 else INK)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    return tb


def card(slide, x, y, w, h, head, body, col, fill=TINT, head_size=17, body_size=14):
    box(slide, x, y, w, h, fill=fill)
    text(slide, x + 0.25, y + 0.15, w - 0.5, h - 0.25, [[(head, {'bold': True, 'size': head_size, 'color': col})],
                                                      [(body, {'size': body_size})]], margin=0, spacing=4)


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

# ================================================================ 2. problem
s = new(); title(s, 'A silent disease and a screening gap')
for i, (big, lab, col) in enumerate([
        ('Silent', 'No symptoms until a bone breaks, often the hip, wrist or spine after a minor fall', CORAL),
        ('65', 'Age at which routine DXA bone-density screening starts in the U.S.', NAVY),
        ('0.63\u20130.66', 'Accuracy (AUC) of current risk tools in women aged 50\u201364, where 0.5 is a coin flip', TEAL)]):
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

# ================================================================ 3. question
s = new(); title(s, 'Question and hypothesis')
for i, (b, h, body, col) in enumerate([
        ('Q', 'Question', 'Can machine learning, using only information from a primary-care visit, find '
                          'postmenopausal women aged 50\u201365 with low bone density?', NAVY),
        ('H', 'Hypothesis', 'A model using 15 specialist-chosen risk factors will do better than the OST formula.', TEAL)]):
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

# ================================================================ 4. what is in an NHANES download
s = new(); title(s, 'What an NHANES download looks like')
text(s, 0.6, 1.3, 7.4, 0.4, 'EACH 2-YEAR CYCLE ARRIVES AS SEPARATE FILES (\u201cMODULES\u201d)', size=13, bold=True,
     color=MUTED, margin=0)
groups = [('Interview', 'questions asked at home', NAVY,
           [('DEMO', 'age, sex, race, income'), ('RHQ', 'menopause, estrogen'), ('OSQ', 'fractures, family history'),
            ('MCQ', 'medical conditions'), ('DIQ', 'diabetes'), ('SMQ', 'smoking'), ('ALQ', 'alcohol'),
            ('DPQ', 'depression (PHQ-9)'), ('SLQ', 'sleep'), ('PAQ', 'physical activity'), ('DR1TOT', 'diet recall')]),
          ('Exam', 'mobile exam centre', TEAL, [('BMX', 'weight, height, BMI'), ('DXXFEM', 'hip DXA scan')]),
          ('Lab', 'blood sample', AMBER, [('VID', 'vitamin D')])]
x = 0.6
for gname, gsub, col, mods in groups:
    w = 3.55 if gname == 'Interview' else 1.85
    box(s, x, 1.75, w, 4.35, fill=TINT)
    text(s, x + 0.15, 1.85, w - 0.3, 0.6, [[(gname, {'bold': True, 'size': 17, 'color': col})],
                                          [(gsub, {'size': 11, 'color': MUTED})]], margin=0)
    cols = 2 if gname == 'Interview' else 1
    for k, (code, what) in enumerate(mods):
        cx = x + 0.15 + (k % cols) * 1.7
        cy = 2.55 + (k // cols) * 0.58
        box(s, cx, cy, 1.6 if cols == 2 else w - 0.3, 0.5, fill=WHITE, line='C9D1DA')
        text(s, cx + 0.06, cy, (1.5 if cols == 2 else w - 0.42), 0.5,
             [[(code, {'bold': True, 'size': 11, 'color': col})], [(what, {'size': 9, 'color': INK})]],
             margin=0, anchor=MSO_ANCHOR.MIDDLE)
    x += w + 0.15
text(s, 0.6, 6.2, 7.6, 0.6, [[('Answer key: ', {'bold': True, 'color': CORAL}),
                              ('the hip DXA scan (DXXFEM). Everything else is a possible predictor.', {})]],
     size=14, margin=0)
# right: what a raw file looks like
box(s, 8.45, 1.3, 4.25, 3.15, fill=NAVY)
text(s, 8.7, 1.4, 3.8, 0.4, 'INSIDE A FILE (illustrative)', size=12, bold=True, color='8FD3CF', margin=0)
text(s, 8.7, 1.8, 3.8, 1.2, [[('SEQN   RHQ060   OSQ010A', {'font': 'Courier New', 'size': 13, 'color': 'F6C97A', 'bold': True})],
                             [('xxxxx      51           2', {'font': 'Courier New', 'size': 13, 'color': 'E3E8EF'})],
                             [('xxxxx      48           1', {'font': 'Courier New', 'size': 13, 'color': 'E3E8EF'})]],
     margin=0)
text(s, 8.7, 2.95, 3.8, 1.45, [[('Code names, not words: ', {'bold': True, 'color': WHITE}),
                               ('RHQ060 = age at last period; OSQ010A = ever broke a hip.', {'color': 'D5DCE6'})],
                              [('Coded answers: ', {'bold': True, 'color': WHITE}),
                               ('1 = yes, 2 = no, 7 / 9 = refused / don\u2019t know.', {'color': 'D5DCE6'})]],
     size=13, margin=0, spacing=4)
for i, (big, lab) in enumerate([('70', 'files: 14 modules \u00d7 5 cycles'), ('56,769', 'people, linked across files by ID (SEQN)')]):
    y = 4.6 + i * 1.1
    box(s, 8.45, y, 4.25, 1.0, fill=TINT)
    text(s, 8.7, y, 1.6, 1.0, big, size=28, bold=True, font=HEAD, color=TEAL, margin=0, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 10.3, y, 2.3, 1.0, lab, size=13, margin=0, anchor=MSO_ANCHOR.MIDDLE)
footer(s, n, 'Cycles: 2005\u201306, 2007\u201308, 2009\u201310, 2013\u201314, 2017\u2013March 2020. 2011\u201312 had no hip scan; '
       '2017\u201318 is already inside the 2017\u20132020 files.')

# ================================================================ 5. raw NHANES to cohort
s = new(); title(s, 'From raw NHANES files to my cohort')
steps = [('1', 'Download', '70 files'), ('2', 'Keep', '77 named columns'), ('3', 'Decode', 'codes \u2192 values, refusals \u2192 blank'),
         ('4', 'Join + stack', 'link on SEQN, 5 cycles'), ('5', 'Build', '15 predictors + T-score')]
for i, (b, h, sub) in enumerate(steps):
    x = 0.6 + i * 2.48
    box(s, x, 1.35, 2.25, 1.05, fill=TINT)
    badge(s, x + 0.12, 1.6, b, fill=TEAL, d=0.5, size=16)
    text(s, x + 0.72, 1.4, 1.5, 0.95, [[(h, {'bold': True, 'size': 15, 'color': NAVY})], [(sub, {'size': 11, 'color': MUTED})]],
         margin=0, anchor=MSO_ANCHOR.MIDDLE)
    if i < 4:
        arrow(s, x + 2.27, 1.875, x + 2.46, 1.875, color=MUTED, width=2)
cd = CategoryChartData()
cats = ['NHANES respondents', 'Female', 'Aged 50\u201365', 'Hip DXA scan', 'Postmenopausal']
vals = [56769, 28644, 4317, 3318, 2820]
cd.categories = cats[::-1]; cd.add_series('n', vals[::-1])
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.45), Inches(2.6), Inches(7.0), Inches(4.2), cd)
ch = gf.chart; style_chart(ch, 14); ch.has_title = False
pl = ch.plots[0]; pl.gap_width = 45; pl.has_data_labels = True
dl = pl.data_labels; dl.number_format = '#,##0'; dl.number_format_is_linked = False
dl.position = XL_LABEL_POSITION.OUTSIDE_END; dl.font.size = Pt(14); dl.font.bold = True
for i in range(len(vals)):
    pt = pl.series[0].points[i]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = rgb(TEAL if i == 0 else NAVY)
va = ch.value_axis; va.visible = False; va.has_major_gridlines = False; va.maximum_scale = 75000
ch.category_axis.tick_labels.font.size = Pt(14); ch.category_axis.format.line.fill.background()
text(s, 7.85, 2.65, 4.85, 0.4, 'WOMEN PER CYCLE', size=13, bold=True, color=MUTED, margin=0)
table(s, [('2005\u201306', '2007\u201308', '2009\u201310', '2013\u201314', '2017\u201320'),
          ('337', '539', '525', '547', '872')], 7.85, 3.05, 4.85, [0.97] * 5, size=13, row_h=0.45)
box(s, 7.85, 4.25, 4.85, 2.55, fill=NAVY)
text(s, 8.15, 4.35, 4.3, 2.4,
     [[('I audited my own data', {'bold': True, 'size': 17, 'color': 'F6C97A'})],
      [('The CDC re-released 2017\u201318 inside the 2017\u20132020 files under new IDs. Loading both counted 176 women '
        'twice. I removed the duplicate cycle and added a check that stops the program if it happens again.',
        {'size': 14, 'color': 'E3E8EF'})]], margin=0, spacing=6, anchor=MSO_ANCHOR.MIDDLE)
footer(s, n, 'Postmenopausal = periods stopped, from the reproductive-health questions. Duplicates were found in the original White-only cohort.')

# ================================================================ 6. the answer key
s = new(); title(s, 'The answer key: the T-score from the hip scan')
box(s, 0.6, 1.4, 6.6, 1.5, fill=NAVY)
text(s, 0.9, 1.45, 6.1, 1.4, [[('T-score = (her bone density \u2212 young-adult average) \u00f7 young-adult SD', {'bold': True, 'size': 17, 'color': WHITE})],
                             [('Calculated at the femoral neck and total hip; the lower (worse) one counts.', {'size': 14, 'color': 'D5DCE6'})]],
     margin=0, spacing=6, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.6, 3.15, 6.6, 0.4, 'WORKED EXAMPLE', size=13, bold=True, color=MUTED, margin=0)
table(s, [('Site', 'Her density', 'Calculation', 'T-score'),
          ('Femoral neck', '0.700', '(0.700 \u2212 0.858) \u00f7 0.120', '\u22121.317'),
          ('Total hip', '0.800', '(0.800 \u2212 0.942) \u00f7 0.122', '\u22121.164'),
          ('Her T-score', '', 'lower of the two', '\u22121.317')],
      0.6, 3.55, 6.6, [1.5, 1.2, 2.7, 1.2], size=13, highlight=3, row_h=0.45)
text(s, 0.6, 5.5, 6.6, 1.2, 'She is osteopenia or worse (yes) but not osteoporosis (no).', size=15, italic=True, color=MUTED, margin=0)
tscale(s, 7.6, 1.45, 5.1, 0.45, short=True)
for i, (big, lab, col) in enumerate([('1,453', 'osteopenia or worse (T \u2264 \u22121.0), 52%', AMBER),
                                     ('156', 'osteoporosis (T \u2264 \u22122.5), 5.5%', CORAL)]):
    x = 7.6 + i * 2.6
    text(s, x, 2.0, 2.45, 0.7, big, size=32, bold=True, font=HEAD, color=col, margin=0, anchor=MSO_ANCHOR.BOTTOM)
    text(s, x, 2.75, 2.45, 0.7, lab, size=13, margin=0)
card(s, 7.6, 3.65, 5.1, 1.45, 'The cut-off labels (yes / no)', 'train the 5 classifier models', NAVY)
card(s, 7.6, 5.3, 5.1, 1.45, 'The T-score number itself', 'trains the 3 regressor models', TEAL)
footer(s, n, 'Reference values: young women in NHANES III (Looker 1998), used for every race as ISCD recommends. The scan is never a model input.')

# ================================================================ 7. specialist-selected predictors
s = new(); title(s, '15 predictors chosen with an osteoporosis specialist')
pg = [('Demographic', 'Age \u00b7 income-to-poverty ratio', NAVY), ('Body size', 'Weight \u00b7 BMI', TEAL),
      ('Reproductive', 'Years since menopause \u00b7 ever used estrogen', CORAL),
      ('Medical history', 'Prior fracture \u00b7 diabetes \u00b7 steroid use', NAVY),
      ('Family history', 'Parent broke a hip \u00b7 family history of osteoporosis', TEAL),
      ('Lifestyle', 'Ever smoked \u00b7 alcohol (none / under 3 / 3+ a day)', CORAL),
      ('Mood and sleep', 'PHQ-9 depression score \u00b7 hours of sleep', AMBER)]
for i, (h, b, col) in enumerate(pg):
    r, c = divmod(i, 4)
    x = 0.6 + c * 3.08
    y = 1.4 + r * 1.7
    card(s, x, y, 2.88, 1.5, h, b, col, head_size=16, body_size=14)
box(s, 9.84, 3.1, 2.88, 1.5, fill=NAVY)
text(s, 10.05, 3.15, 2.5, 1.4, [[('No scan, no blood test', {'bold': True, 'size': 15, 'color': 'F6C97A'})],
                                [('All asked or measured at an ordinary visit.', {'size': 13, 'color': 'E3E8EF'})]],
     margin=0, anchor=MSO_ANCHOR.MIDDLE, spacing=4)
for i, (h, b, col) in enumerate([
        ('Fixed before training', 'The list was agreed with the specialist first, so results could not steer it.', TEAL),
        ('Leak-proof', 'Inputs are an allow-list; if any scan value appears, the program stops.', NAVY),
        ('Missing answers (3.4%)', 'Filled with the median, learned inside each training round. Nobody dropped: '
                                   'that would lose 45% of osteoporosis cases.', CORAL)]):
    x = 0.6 + i * 4.1
    card(s, x, 4.95, 3.85, 1.6, h, b, col, fill=TINT2, head_size=16, body_size=14)
footer(s, n, 'Alcohol takes two yes/no columns, so the models see 16 columns. Highest missingness: alcohol 14.6%, income 10.0%.')

# ================================================================ 8. the 8 models
s = new(); title(s, 'Eight models: 5 learn the label, 3 learn the T-score')
for i, (h, col) in enumerate([('Fill gaps (median)', NAVY), ('Rescale (average 0, spread 1)', TEAL), ('Model', CORAL)]):
    x = 0.6 + i * 4.1
    box(s, x, 1.3, 3.75, 0.6, fill=col)
    text(s, x, 1.3, 3.75, 0.6, h, size=15, bold=True, color=WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, margin=0)
    if i < 2:
        arrow(s, x + 3.78, 1.6, x + 4.07, 1.6, color=MUTED, width=2)
for i, (h, sub, models, out, col) in enumerate([
        ('5 classifiers', 'learn the yes / no label', ['Logistic regression', 'Elastic-net logistic regression',
                                                       'Random forest (500 trees)', 'LightGBM (boosted trees)', 'XGBoost (boosted trees)'],
         'Output: a 0\u20131 risk score', NAVY),
        ('3 regressors', 'learn the actual T-score', ['Ridge regression \u2192 T-score', 'Random forest \u2192 T-score',
                                                      'LightGBM \u2192 T-score'],
         'Output: predicted T-score, flipped (\u00d7 \u22121) so higher = riskier', TEAL)]):
    x = 0.6 + i * 6.15
    box(s, x, 2.15, 5.95, 3.55, fill=TINT)
    text(s, x + 0.3, 2.25, 5.4, 0.8, [[(h, {'bold': True, 'size': 22, 'color': col, 'font': HEAD})],
                                     [(sub, {'size': 14, 'color': MUTED})]], margin=0)
    bullets(s, x + 0.3, 3.1, 5.4, 1.9, models, size=15, gap=3)
    box(s, x + 0.3, 4.95, 5.35, 0.6, fill=col)
    text(s, x + 0.45, 4.95, 5.1, 0.6, out, size=13, bold=True, color=WHITE, margin=0, anchor=MSO_ANCHOR.MIDDLE)
box(s, 0.6, 5.95, 12.1, 0.85, fill=NAVY)
text(s, 0.9, 5.95, 11.5, 0.85,
     [[('Same women, same 16 columns for all 8. ', {'bold': True, 'color': 'F6C97A'}),
       ('Only the answer key differs. The rare osteoporosis group is weighted up so models cannot just say \u201cno\u201d to everyone.',
        {'color': 'E3E8EF'})]], size=15, margin=0, anchor=MSO_ANCHOR.MIDDLE)
footer(s, n, 'Boosted trees: 150 small trees, depth 2, strong penalties. All eight are graded by the same AUC, so they can compete fairly.')

# ================================================================ 9. cross-validation
s = new(); title(s, 'Testing on women the model has never seen')
s.shapes.add_picture(os.path.join(CH, 'explainer_cv.png'), Inches(0.5), Inches(1.75), width=Inches(6.2))
s.shapes.add_picture(os.path.join(CH, 'explainer_nested.png'), Inches(6.85), Inches(1.95), width=Inches(6.0))
text(s, 0.6, 1.3, 6.0, 0.45, [[('1  5-fold cross-validation', {'bold': True, 'color': NAVY})]], size=17, margin=0)
text(s, 6.95, 1.3, 5.8, 0.45, [[('2  Nested: choose the model inside training only', {'bold': True, 'color': TEAL})]], size=17, margin=0)
text(s, 0.6, 4.4, 6.0, 0.9, 'Each woman is tested exactly once, by a model that never saw her.', size=14, color=MUTED, margin=0, italic=True)
text(s, 6.95, 4.25, 5.8, 0.9, 'All 8 models try out on the training women; only the winner meets the locked test group.',
     size=14, color=MUTED, margin=0, italic=True)
for i, (h, b, col) in enumerate([
        ('Why nested?', 'Picking the best of 8 on the test women would be lucky, like reporting your best of 8 practice tests.', NAVY),
        ('Graded by AUC', 'Chance a woman with the condition gets a higher score than one without. 0.5 = coin flip.', TEAL),
        ('Fair against OST', 'Same women, same AUC, and a 1,000-resample paired bootstrap for the 95% interval.', CORAL)]):
    card(s, 0.6 + i * 4.1, 5.2, 3.85, 1.6, h, b, col, head_size=16, body_size=13)
footer(s, n, '5 outer \u00d7 3 inner folds, stratified, fixed seed 42, so every run gives the same answer.')

# ================================================================ 10. headline result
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

# ================================================================ 11. which model won
s = new(); title(s, 'Which model won? Simple T-score models')
names = ['Ridge \u2192 T', 'Logistic', 'Elastic net', 'LightGBM \u2192 T', 'LightGBM', 'XGBoost', 'RF \u2192 T', 'Random forest']
aucs = [0.758, 0.756, 0.756, 0.756, 0.754, 0.751, 0.748, 0.742]
is_reg = [True, False, False, True, False, False, True, False]
cd = CategoryChartData(); cd.categories = names[::-1]; cd.add_series('AUC', aucs[::-1])
gf = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.45), Inches(1.75), Inches(6.3), Inches(4.6), cd)
ch = gf.chart; style_chart(ch, 13); ch.has_title = False
pl = ch.plots[0]; pl.gap_width = 40; pl.has_data_labels = True
pl.data_labels.number_format = '0.000'; pl.data_labels.number_format_is_linked = False
pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END; pl.data_labels.font.size = Pt(13)
for i, r in enumerate(is_reg[::-1]):
    pt = pl.series[0].points[i]; pt.format.fill.solid(); pt.format.fill.fore_color.rgb = rgb(TEAL if r else NAVY)
va = ch.value_axis; va.minimum_scale = 0.70; va.maximum_scale = 0.77; va.visible = False; va.has_major_gridlines = False
ch.category_axis.format.line.fill.background()
text(s, 0.6, 1.3, 6.2, 0.45, [[('Osteopenia or worse, same 5 folds:  ', {'bold': True, 'color': INK}),
                              ('\u25a0 regressor  ', {'bold': True, 'color': TEAL}), ('\u25a0 classifier', {'bold': True, 'color': NAVY})]],
     size=14, margin=0)
text(s, 0.6, 6.35, 6.2, 0.45, 'All eight within 0.02 of each other: a very close race.', size=14, italic=True, color=MUTED, margin=0)
text(s, 7.15, 1.3, 5.55, 0.45, 'WINNER OF EACH NESTED ROUND', size=13, bold=True, color=MUTED, margin=0)
table(s, [('Round', 'Osteopenia+', 'Osteoporosis'),
          ('1', 'Elastic net', 'Ridge \u2192 T'), ('2', 'Ridge \u2192 T', 'Ridge \u2192 T'),
          ('3', 'Ridge \u2192 T', 'Ridge \u2192 T'), ('4', 'Elastic net', 'LightGBM \u2192 T'),
          ('5', 'LightGBM \u2192 T', 'Ridge \u2192 T')], 7.15, 1.75, 5.55, [1.05, 2.25, 2.25], size=13, row_h=0.4)
box(s, 7.15, 4.35, 5.55, 2.45, fill=NAVY)
text(s, 7.45, 4.45, 5.0, 2.3,
     [[('8 of 10', {'bold': True, 'size': 34, 'color': 'F6C97A', 'font': HEAD}),
       ('  rounds won by a T-score regressor', {'bold': True, 'size': 15, 'color': WHITE})],
      [('Ridge \u2192 T won 6, including 4 of 5 for osteoporosis. It learns from every woman\u2019s real T-score, '
        'not just yes / no, and the relationships are mostly straight lines.', {'size': 14, 'color': 'E3E8EF'})]],
     margin=0, spacing=6, anchor=MSO_ANCHOR.MIDDLE)
footer(s, n, 'Bars: 5-fold AUC of each model on the same folds. The headline numbers come from the nested procedure, not from any single bar.')

# ================================================================ 12. predicted T: rank, don't cut
s = new(); title(s, 'Predicting the T-score: rank it, don\u2019t cut it')
for i, (big, lab, col) in enumerate([('0.30', 'R\u00b2: explains about 30% of the differences in T-score', NAVY),
                                     ('0.7', 'typical error in T-score points', NAVY)]):
    x = 0.6 + i * 3.05
    box(s, x, 1.4, 2.85, 1.6, fill=TINT)
    text(s, x + 0.25, 1.4, 2.4, 0.8, big, size=38, bold=True, font=HEAD, color=col, margin=0, anchor=MSO_ANCHOR.BOTTOM)
    text(s, x + 0.25, 2.25, 2.45, 0.75, lab, size=13, margin=0)
text(s, 0.6, 3.25, 5.9, 0.4, 'PREDICTIONS ARE PULLED TOWARD THE AVERAGE', size=13, bold=True, color=MUTED, margin=0)
table(s, [('Group', 'Real average T', 'Predicted'),
          ('Osteoporosis', '\u22122.88', '\u22121.58'),
          ('Osteopenia only', '\u22121.64', '\u22121.17'),
          ('Normal', '\u22120.11', '\u22120.70')], 0.6, 3.65, 5.9, [2.3, 1.8, 1.8], size=14, highlight=1, row_h=0.45)
text(s, 0.6, 5.55, 5.9, 1.2, 'Like a cautious weather forecast that never predicts a heatwave: the order is right, '
     'the extremes are squeezed.', size=14, italic=True, color=MUTED, margin=0)
box(s, 6.9, 1.4, 5.8, 2.35, fill='FBE3E6')
text(s, 7.2, 1.5, 5.3, 2.15, [[('Cut at \u22122.5', {'bold': True, 'size': 17, 'color': CORAL})],
                             [('3 of 156', {'bold': True, 'size': 40, 'color': CORAL, 'font': HEAD})],
                             [('osteoporosis cases found (only 5 women flagged)', {'size': 14})]], margin=0, spacing=2)
box(s, 6.9, 3.95, 5.8, 2.85, fill=TINT2)
text(s, 7.2, 4.05, 5.3, 2.65, [[('Rank, then flag the lowest 25%', {'bold': True, 'size': 17, 'color': TEAL})],
                              [('109 of 156', {'bold': True, 'size': 40, 'color': TEAL, 'font': HEAD})],
                              [('osteoporosis cases found. Ranking is exactly what AUC measures, which is why the '
                                'T-score models score 0.82.', {'size': 14})]], margin=0, spacing=2)
footer(s, n, 'Ridge \u2192 T-score, out-of-fold predictions on 2,820 women. Extra check suggested by a data scientist; not in the project output tables.')

# ================================================================ 13. drivers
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

# ================================================================ 14. clinic use
s = new(); title(s, 'What it means in a clinic')
text(s, 0.6, 1.3, 7.3, 0.4, 'SAME NUMBER OF DXA SCANS: WHO DOES EACH TOOL FIND?', size=13, bold=True, color=MUTED, margin=0)
table(s, [('Scans ordered', 'Osteoporosis: OST', 'Model', 'Osteopenia+: OST', 'Model'),
          ('37% of women', '121', '125', '780', '778'),
          ('48% of women', '137', '140', '963', '964'),
          ('60% of women', '142', '146', '1,109', '1,118')], 0.6, 1.7, 7.3, [1.8, 1.55, 1.05, 1.75, 1.15],
      size=14, row_h=0.5, bold_cols=(2,))
text(s, 0.6, 4.05, 7.3, 0.8, [[('Osteoporosis: 3\u20134 more cases found ', {'bold': True, 'color': CORAL}),
                             ('for the same scans. Osteopenia or worse: about the same.', {})]], size=15, margin=0)
box(s, 0.6, 5.0, 7.3, 1.8, fill=TINT2)
text(s, 0.9, 5.05, 6.8, 1.7,
     [[('Patient E: 58 years, 75 kg, prior fracture', {'bold': True, 'size': 16, 'color': TEAL})],
      [('OST 3.4 \u2192 not flagged.  Model 64% \u2192 scan.', {'bold': True, 'size': 16})],
      [('OST ignores fractures. 221 women with a prior fracture were not flagged by OST; 52% of them had osteopenia or worse.',
        {'size': 13, 'color': MUTED})]], margin=0, spacing=4)
text(s, 8.3, 1.3, 4.4, 0.4, 'IF THE CLINIC SCANS AT RISK \u2265 35%', size=13, bold=True, color=MUTED, margin=0)
for i, (big, lab, col) in enumerate([('75 of 100', 'women sent for a scan (1 in 4 skip it)', NAVY),
                                     ('89%', 'of osteopenia or worse found', TEAL),
                                     ('152 / 156', 'women with osteoporosis found', CORAL)]):
    y = 1.7 + i * 1.72
    box(s, 8.3, y, 4.4, 1.55, fill=TINT)
    text(s, 8.55, y + 0.05, 4.0, 0.85, big, size=34, bold=True, font=HEAD, color=col, margin=0, anchor=MSO_ANCHOR.BOTTOM)
    text(s, 8.55, y + 0.9, 4.0, 0.6, lab, size=14, margin=0)
footer(s, n, 'Web-tool model (unweighted logistic regression), out-of-fold predictions. The equal-scans comparison is an extra check, not in the output tables.')

# ================================================================ 15. groups and time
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

# ================================================================ 16. web tool
s = new(); title(s, 'From model to a tool patients can try')
for path, x, y, h, cap in [(os.path.join(CH, 'web_form.png'), 0.6, 1.45, 4.5, '1. Plain-language questions'),
                           (os.path.join(CH, 'web_result.png'), 4.85, 1.45, 4.5, '2. A clear answer and next step')]:
    pic = s.shapes.add_picture(path, Inches(x), Inches(y), height=Inches(h))
    pic.line.color.rgb = rgb('C9D1DA'); pic.line.width = Pt(1)
    text(s, x, y + h + 0.08, pic.width / 914400, 0.4, cap, size=14, bold=True, color=NAVY, margin=0)
for i, (h, b, col) in enumerate([
        ('Same science', 'Same 15 predictors. Logistic regression, AUC 0.756; its percentages match reality.', TEAL),
        ('Private', 'One file that works offline. Nothing typed is sent or saved.', NAVY),
        ('Safeguards', 'Checks age and menopause, shows a crisis line, says it is not a diagnosis.', CORAL)]):
    y = 1.45 + i * 1.55
    box(s, 10.15, y, 2.55, 1.4, fill=TINT)
    text(s, 10.3, y + 0.08, 2.3, 1.3, [[(h, {'bold': True, 'size': 15, 'color': col})], [(b, {'size': 12})]], margin=0, spacing=2)
box(s, 0.6, 6.4, 12.1, 0.5, fill='FBE3E6')
text(s, 0.85, 6.4, 11.6, 0.5, 'Prototype only: it needs clinician review and outside validation before anyone uses it for real.',
     size=14, bold=True, color=CORAL, margin=0, anchor=MSO_ANCHOR.MIDDLE)

# ================================================================ 17. conclusions
s = new(dark=True); title(s, 'Conclusions and next steps', dark=True)
for i, (h, b, col, bcol) in enumerate([
        ('Works for all races', 'Visit information alone identified low bone density in 2,820 women (AUC 0.757 / 0.822).', '8FD3CF', TEAL),
        ('Beats OST for osteoporosis', '0.822 vs 0.800 (+0.021). Comparable to OST for osteopenia or worse.', 'F2B5BE', CORAL),
        ('Lessons learned', 'Simple T-score models won, weight carries most of the signal, and auditing my own data changed the answer.', 'F6C97A', AMBER)]):
    x = 0.6 + i * 4.1
    box(s, x, 1.5, 3.85, 2.55, fill='26385A')
    badge(s, x + 0.3, 1.75, str(i + 1), fill=bcol, d=0.55)
    text(s, x + 1.0, 1.7, 2.7, 0.65, h, size=18, bold=True, color=col, margin=0, anchor=MSO_ANCHOR.MIDDLE)
    text(s, x + 0.3, 2.5, 3.3, 1.5, b, size=15, color='E3E8EF', margin=0)
for i, (h, items, col) in enumerate([
        ('Limitations', ['Not yet tested in a clinic', 'Only 156 osteoporosis cases', 'Hip scans only; survey answers, not records'], 'F2B5BE'),
        ('Next steps', ['Validate in a clinic population', 'Better predictors to sharpen the T-score estimate',
                        'Clinician review of the patient tool'], '8FD3CF')]):
    x = 0.6 + i * 6.15
    box(s, x, 4.3, 5.9, 2.5, fill='26385A')
    text(s, x + 0.3, 4.4, 5.3, 0.5, h, size=18, bold=True, color=col, margin=0)
    bullets(s, x + 0.3, 4.95, 5.3, 1.8, items, size=15, color='E3E8EF', gap=4)
footer(s, n, dark=True)

# ================================================================ 18. thanks
s = new(dark=True); title(s, 'Thank you', dark=True)
text(s, 0.6, 1.5, 6.0, 2.6,
     [[('Acknowledgements', {'bold': True, 'size': 18, 'color': '8FD3CF'})],
      [('[Specialist name], osteoporosis specialist: variable selection and clinical advice', {})],
      [('[Mentor / teacher names]', {})],
      [('CDC National Center for Health Statistics: NHANES public data', {})]],
     size=16, color='E3E8EF', margin=0, spacing=8)
text(s, 0.6, 4.6, 6.0, 1.0, 'Questions?', size=44, bold=True, font=HEAD, color=WHITE, margin=0)
text(s, 7.0, 1.5, 5.8, 0.4, 'Key references', size=18, bold=True, color='8FD3CF', margin=0)
text(s, 7.0, 2.0, 5.8, 4.5, [[(r, {})] for r in [
    'USPSTF. Screening for osteoporosis to prevent fractures. JAMA 2025;333:498\u2013508.',
    'Zheng HW et al. JAMA Netw Open 2025;8:e250626.',
    'Geusens P et al. Mayo Clin Proc 2002;77:629\u2013637 (OST).',
    'Looker AC et al. Osteoporos Int 1998;8:468\u2013489.',
    'Collins GS et al. TRIPOD+AI. BMJ 2024;385:e078378.']], size=14, color='C9D3E0', margin=0, spacing=8)
footer(s, n, dark=True)

assert n == len(NOTES), (n, len(NOTES))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'Science_Fair_15min_Slides.pptx')
prs.save(out)
total = sum(int(t.split(':')[0]) * 60 + int(t.split(':')[1]) for t, _ in NOTES)
print('saved', out, n, 'slides,', f'{total // 60}:{total % 60:02d} of talk')

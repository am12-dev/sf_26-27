"""Clinician view of the web-tool model (Word): how it predicts, example patients, head-to-head with OST.

Run:  python build_clinician_tables.py
Odds ratios and patient examples come from web_tool/model_params.json; the head-to-head uses
5-fold out-of-fold predictions of the same model (ad hoc check, not in outputs/).
"""
import os
from docgen import new_document, render

HERE = os.path.dirname(os.path.abspath(__file__))
d = new_document('How the Model Predicts: A Clinician\u2019s View',
                 'Web-tool model (unweighted logistic regression), 2,820 postmenopausal women aged 50\u201365, NHANES.')
render(d, [
    ('h1', '1. How each answer changes risk'),
    ('p', 'Odds of osteopenia or worse (T-score \u2264 \u22121.0). Above 1 raises risk; below 1 lowers it.'),
    ('table', [['Answer', 'Effect on her odds'],
               ['Each extra 10 kg of body weight', '\u00d7 0.47 (roughly halves the odds)'],
               ['Prior fracture', '\u00d7 2.09 (doubles the odds)'],
               ['Family history of osteoporosis', '\u00d7 1.37'],
               ['Each 5 years older', '\u00d7 1.22'],
               ['Parent broke a hip', '\u00d7 1.21'],
               ['Ever smoked', '\u00d7 1.16'],
               ['Steroid use', '\u00d7 1.14'],
               ['Depression score (PHQ-9) 5 points higher', '\u00d7 1.10'],
               ['Each 5 years since menopause', '\u00d7 1.07'],
               ['Diabetes', '\u00d7 0.77'],
               ['Ever used estrogen', '\u00d7 0.88']],
     [3.6, 2.9]),
    ('p', 'Weight and BMI are both in the model; 10 kg heavier at the same height works out to about \u00d7 0.55 overall.'),
    ('h1', '2. Example patients'),
    ('table', [['Patient', 'Model: risk of osteopenia or worse', 'OST score (under 2 = flag)'],
               ['A. 62 y, 55 kg, prior fracture, family history', '91% \u2192 scan', '\u22121.4 \u2192 flag'],
               ['F. 64 y, 70 kg, no risk factors', '61% \u2192 scan', '1.2 \u2192 flag'],
               ['E. 58 y, 75 kg, prior fracture', '64% \u2192 scan', '3.4 \u2192 not flagged'],
               ['B. 58 y, 75 kg, no risk factors', '46% \u2192 scan', '3.4 \u2192 not flagged'],
               ['D. 60 y, 80 kg, no risk factors', '41% \u2192 scan', '4.0 \u2192 not flagged'],
               ['G. 52 y, 90 kg, no risk factors', '20% \u2192 can wait', '7.6 \u2192 not flagged'],
               ['C. 55 y, 100 kg, no risk factors', '13% \u2192 can wait', '9.0 \u2192 not flagged']],
     [2.8, 2.0, 1.7]),
    ('p', 'Height 163 cm except A (160 cm) and C (165 cm). Model referral line: 35%.'),
    ('h1', '3. Head-to-head with OST: same number of DXA scans'),
    ('table', [['Scans ordered', 'Osteopenia or worse found (of 1,453): OST', 'Model',
                'Osteoporosis found (of 156): OST', 'Model'],
               ['37% of women (OST < 2)', '780', '778', '121', '125'],
               ['48% of women (OST < 3)', '963', '964', '137', '140'],
               ['60% of women (OST < 4)', '1,109', '1,118', '142', '146']],
     [1.8, 1.4, 0.8, 1.4, 0.8]),
    ('h1', '4. Referral cut-offs (model)'),
    ('table', [['Scan if risk \u2265', 'Scans per 100 women', 'Osteopenia or worse found', 'Osteoporosis found (of 156)'],
               ['30%', '80', '93%', '152'],
               ['35% (default)', '75', '89%', '152'],
               ['40%', '69', '84%', '150'],
               ['50%', '56', '74%', '144']],
     [1.4, 1.6, 1.8, 1.7]),
    ('p', 'Sections 1, 2 and 4 come from web_tool/model_params.json. Section 3 is an extra check on the same model\u2019s '
          'out-of-fold predictions and is not in the project output tables.'),
])
out = os.path.join(HERE, 'Clinician_Model_Tables.docx')
d.save(out)
print('saved', out)

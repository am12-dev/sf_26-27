"""Bullet-point talk guide (Word) for the short deck. Content comes from short_slide_content.py.

Run:  python build_short_talk_guide.py [optional output path]
"""
import os
import sys

from docgen import new_document, render
from short_slide_content import SHORT_SLIDES

HERE = os.path.dirname(os.path.abspath(__file__))


def secs(t):
    m, s = t.split(':'); return int(m) * 60 + int(s)


total = sum(secs(s['time']) for s in SHORT_SLIDES)
d = new_document('Short Talk Guide',
                 f'{len(SHORT_SLIDES)} slides, about {total // 60} min {total % 60:02d} s. '
                 'Talking points for each slide, not a word-for-word script.')

render(d, [
    ('h1', 'How to use this guide'),
    ('b', [
        '**Talk, don\u2019t read.** Each slide has 3\u20135 points. The bold words are the cue; the description reminds you what to say about it.',
        '**Practise with a timer.** The times add up to about '
        f'{total // 60} min {total % 60:02d} s, leaving room under a 7-minute limit for pauses.',
        '**Speaker notes.** The same points are in the PowerPoint speaker notes, so you can see them in Presenter View.',
        '**Always name the target.** Say \u201cbeats OST for osteoporosis\u201d and \u201ccomparable for osteopenia or worse\u201d. Never say it beats OST for both.',
        'Replace every [bracketed placeholder] on slides 1 and 12 before presenting.',
    ]),
    ('table', [['#', 'Slide', 'Time']] + [[str(i + 1), s['title'], s['time']] for i, s in enumerate(SHORT_SLIDES)]
     + [['', 'Total', f'{total // 60}:{total % 60:02d}']], [0.4, 4.9, 0.8]),
])

for i, s in enumerate(SHORT_SLIDES):
    render(d, [
        ('h2', f'Slide {i + 1}: {s["title"]}  ({s["time"]})'),
        ('b', [f'**{p}**: {desc}' for p, desc in s['points']]),
    ])

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'Short_Talk_Guide.docx')
d.save(out)
print('saved', out, f'total {total // 60}:{total % 60:02d}')

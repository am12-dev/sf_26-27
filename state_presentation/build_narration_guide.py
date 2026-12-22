"""Slide-by-slide narration guide (Word). Content comes from slide_content.py."""
import os
from docgen import new_document, render, toc
from slide_content import SLIDES

HERE = os.path.dirname(os.path.abspath(__file__))

d = new_document('Slide Narration Guide',
                 'State science fair, virtual presentation. One section per slide: what it is for, what is on it, '
                 'a script to adapt, the details behind it, and the questions it invites.')

def mmss(t):
    m, s = t.split(':'); return int(m) * 60 + int(s)
total = sum(mmss(s['time']) for s in SLIDES)

intro = [
    ('h1', 'How to use this guide'),
    ('b', [
        '**Script**: written in your voice. Read it aloud a few times, then say it in your own words. Don\u2019t read it word for word on the day; judges can tell.',
        '**How to read this slide** (results and data slides): a walkthrough of the chart or table, in the order to point at things. Judges who are not statisticians need this.',
        '**Behind the slide**: the numbers and reasons you should know but not necessarily say. This is your safety net for questions.',
        '**Likely questions**: questions this slide tends to prompt, with a suggested answer.',
        'The same script is in the **speaker notes** of the PowerPoint file, so you can see it in Presenter View while you record or present.',
        'Replace every [bracketed placeholder] (your name, school, category, specialist, mentors) before presenting.',
    ]),
    ('h2', 'Timing'),
    ('p', f'At the suggested pace the full deck runs about **{total // 60} min {total % 60:02d} s** without questions. '
          'Check your fair\u2019s time limit. If you need to cut:'),
    ('b', [
        '**To save about 2\u20133 minutes**: merge slides 4 and 6 (data and cohort), say slide 5 (data mapping) in one sentence, skip slide 20 (pre-specified arms; mention it in one sentence on slide 14), and shorten slide 22 (limitations) to the top three.',
        '**To save about 6 minutes**: also drop slide 9 (missing values; one sentence on slide 8), slide 10 (models; one sentence on slide 11 covers it), slide 18 (referral rule; one sentence on slide 17) and slide 23 (next steps; one sentence in conclusions). Keep slides 12, 14, 15, 16 and 17 \u2014 they are the heart of the project.',
        'Never cut slide 12 (the duplicate-record discovery). It shows scientific integrity, which judges reward.',
    ]),
    ('table', [['#', 'Slide', 'Time']] + [[str(i + 1), s['title'], s['time']] for i, s in enumerate(SLIDES)],
     [0.4, 4.9, 0.8]),
    ('h2', 'Tips for a virtual presentation'),
    ('b', [
        'Look at the camera, not the screen, when you deliver your key sentences (the result on slide 14 and the conclusion on slide 21).',
        'Use the mouse pointer or laser pointer to show judges where to look on charts. On slides 13 to 20, use the \u201cHow to read this slide\u201d notes and point at the specific dot or bar you are describing.',
        'Pause after the big numbers (0.757 and 0.822, \u201c+0.021\u201d, \u22120.073). Silence helps them land.',
        'Lead with the win: \u201cthe model beats OST for osteoporosis.\u201d Then state the osteopenia result plainly: comparable to OST. Always name the target; claiming it beats OST for both would be wrong, and apologising for the result undersells it.',
        'Keep a copy of the deep-dive study guide and the numbers cheat sheet open beside you for the Q&A.',
        'If a judge asks something you don\u2019t know, say so, then say how you would find out. That\u2019s a strong answer.',
    ]),
    ('h2', 'The three sentences to land'),
    ('callout', [
        '1. Using only information from an ordinary doctor\u2019s visit, my model identified low bone density in 2,820 women of all races with acceptable, well-calibrated accuracy (AUC 0.757 / 0.822).',
        '2. It beat the guideline OST formula for osteoporosis (+0.021) and was comparable for osteopenia or worse, because body weight and age carry almost all the signal.',
        '3. A hidden duplicate-record problem had inflated my early accuracy by 0.07. Finding and fixing it changed my conclusion.',
    ]),
    ('pagebreak',),
]
render(d, intro)

for i, s in enumerate(SLIDES):
    blocks = [
        ('h1', f'Slide {i + 1}: {s["title"]}'),
        ('p', f'**Time:** about {s["time"]}   \u00b7   **Purpose:** {s["purpose"]}'),
        ('h3', 'What is on the slide'),
        ('p', s['on_slide']),
        ('h3', 'Script (adapt into your own words)'),
        ('callout', s['script'], 'EEF3F6'),
    ]
    if s.get('read'):
        blocks += [('h3', 'How to read this slide (walk the judge through it)'), ('b', s['read'])]
    blocks += [
        ('h3', 'Behind the slide: details to know'),
        ('b', s['explain']),
        ('h3', 'Likely questions'),
        ('qa', s['questions']),
    ]
    if i < len(SLIDES) - 1:
        blocks.append(('pagebreak',))
    render(d, blocks)

out = os.path.join(HERE, 'Slide_Narration_Guide.docx')
import sys
if len(sys.argv) > 1:
    out = sys.argv[1]   # optional output path (e.g. when the default file is open in Office)
d.save(out)
print('saved', out)

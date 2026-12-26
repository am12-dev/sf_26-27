"""Word-for-word script (Word) for the short deck. Text comes from SHORT_SCRIPTS in short_slide_content.py.

Run:  python build_short_script.py [optional output path]
The bullet-point version is build_short_talk_guide.py; both use the same slides and times.
"""
import os
import sys

from docgen import new_document, render
from short_slide_content import SHORT_SCRIPTS, SHORT_SLIDES

HERE = os.path.dirname(os.path.abspath(__file__))
words = sum(len(t.split()) for t in SHORT_SCRIPTS)
mins = words / 150

d = new_document('Short Slide Script',
                 f'Word-for-word script for the {len(SHORT_SLIDES)}-slide deck: {words} words, about '
                 f'{mins:.1f} minutes at a steady 150 words a minute, so pauses still fit under 7 minutes.')
render(d, [
    ('h1', 'How to use this script'),
    ('b', [
        '**Read it aloud several times, then make it yours.** Change any wording that doesn\u2019t sound like you; judges can tell when a script is recited.',
        '**Pause after the big numbers:** 0.822 versus 0.800, the 0.073 duplicate drop, and 151 of 156.',
        '**Always name the target:** beats OST for osteoporosis, comparable for osteopenia or worse.',
        '**Short of time?** Slides 7 and 10 can each lose a sentence. Keep the caveat on slide 8.',
        'Replace [name] and [school] on slide 1. The bullet-point version is in Short_Talk_Guide.docx.',
    ]),
])
for i, (s, t) in enumerate(zip(SHORT_SLIDES, SHORT_SCRIPTS)):
    render(d, [('h2', f'Slide {i + 1}: {s["title"]}  ({s["time"]}, {len(t.split())} words)'),
               ('callout', t, 'EEF3F6')])
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'Short_Slide_Script.docx')
d.save(out)
print('saved', out, words, 'words')

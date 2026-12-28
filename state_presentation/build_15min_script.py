"""Storytelling script (Word) for the 15-minute deck (build_15min_deck.py), one section per slide.

Run:  python build_15min_script.py [optional output path]
Words in [square brackets] are stage directions, not spoken. Times are estimated at 145 words a minute.
"""
import os
import re
import sys

from docgen import new_document, render

HERE = os.path.dirname(os.path.abspath(__file__))

SCRIPT = [
    ('Title', [
        '[Walk to centre. Smile. Pause before speaking.]',
        'Hi, I\u2019m [name] from [school]. My project asks a simple question: can an ordinary visit to the doctor, with no '
        'scan and no blood test, tell us which women have weak bones?',
    ]),
    ('A silent disease and a screening gap', [
        'Picture a 58-year-old woman. She feels completely healthy. One winter morning she slips on her front step, puts out '
        'her hand to catch herself, and breaks her wrist. At the hospital, a scan shows she has osteoporosis. She has had it '
        'for years, and nobody knew.',
        '[Point to the first card.] That is why osteoporosis is called a silent disease. There are no symptoms until a bone breaks.',
        '[Point to 65.] In the U.S., routine bone-density scans start at 65. Under 65, it is up to the doctor to decide who is at '
        'risk. [Point to the third card.] But the tools doctors have for that decision are weak, with accuracy of only 0.63 to '
        '0.66 in women aged 50 to 64, where 0.5 is a coin flip.',
        'So women like her fall through a gap. I wanted to see if I could close it.',
    ]),
    ('Question and hypothesis', [
        'My question was: can machine learning, using only information a primary-care doctor already collects, find '
        'postmenopausal women aged 50 to 65 with low bone density?',
        '[Point right.] To be useful, my model has to beat the tool doctors already have. It\u2019s called OST: 0.2 times weight '
        'minus age. It needs only a scale and a birthdate, so it is a tough, fair bar.',
        'My hypothesis was that a model using 15 risk factors chosen with an osteoporosis specialist would do better than OST. '
        '[Point to the two boxes.] I tested two targets: osteopenia or worse, which is any low bone density, and osteoporosis, '
        'the serious end.',
    ]),
    ('What an NHANES download looks like', [
        'To test this I needed real people with real bone scans. I found that in NHANES, a national health survey run by the '
        'CDC. People are interviewed at home, examined in a mobile clinic, and some get a hip bone-density scan.',
        'But NHANES doesn\u2019t come as one neat spreadsheet. [Sweep across the tiles.] Every two-year cycle arrives as '
        'separate files called modules: demographics, reproductive health, fractures, diabetes, smoking, sleep, and many more. '
        '[Point to the dark box.] Inside each file, the columns are code names. RHQ060 means age at last period. Answers are '
        'codes too: 1 means yes, 2 means no, and 7 or 9 mean refused or don\u2019t know.',
        'I used 14 modules from 5 cycles: 70 files, 56,769 people, all linked by one ID number. [Point to DXXFEM.] And the '
        'most important file is the hip scan. That is my answer key.',
    ]),
    ('From raw NHANES files to my cohort', [
        '[Point along the five steps.] I turned those 70 files into one clean table in five steps. I downloaded them, kept '
        'only 77 named columns, decoded every answer, linked the files person by person and stacked the cycles, and then '
        'built my predictors and the T-score.',
        '[Point to the funnel.] From 56,769 people, I kept women, aged 50 to 65, who had a hip scan and had gone through '
        'menopause. That left 2,820 women of all races.',
        '[Point to the dark box. Slow down here.] And then came the moment that taught me the most. My first results looked '
        'almost too good to be true. So I went looking for a problem, and I found one. The CDC had re-released its 2017\u201318 '
        'survey inside the 2017\u20132020 files, with new ID numbers. Loading both meant 176 women were counted twice. The same '
        'woman could end up in training and in testing, so the model was partly being tested on people it had already seen.',
        'When I removed the duplicates, accuracy dropped by 0.073. It was disappointing, but it was the truth. I added an '
        'automatic check so it can never happen again.',
    ]),
    ('The answer key: the T-score from the hip scan', [
        'Every woman\u2019s scan gives a T-score: how far her bone density is from a healthy young adult\u2019s, in standard '
        'deviations. [Point to the example.] This woman\u2019s femoral neck gives minus 1.317 and her total hip minus 1.164. The '
        'lower one counts, so her T-score is minus 1.317.',
        '[Point to the scale.] Minus 1 or lower is osteopenia or worse: 1,453 women. Minus 2.5 or lower is osteoporosis: 156 women.',
        '[Point to the two cards.] I used this answer key in two ways. The yes-or-no labels train five of my models. The actual '
        'T-score number trains the other three. The scan itself is never an input. It\u2019s only the answer key.',
    ]),
    ('15 predictors chosen with an osteoporosis specialist', [
        'What do the models get to look at? Fifteen predictors, chosen together with an osteoporosis specialist before I '
        'trained anything, so my results could not steer the list.',
        '[Sweep across the cards.] Age and income. Weight and BMI. Years since menopause and estrogen use. Past fractures, '
        'diabetes and steroids. Family history. Smoking and alcohol. Even mood and sleep. Every one can be asked or measured '
        'at an ordinary visit.',
        '[Point to the bottom row.] I built in safeguards. The inputs are an allow-list, and if a scan value ever slips in, '
        'the program stops. Real survey data also has gaps: 3.4% of answers were missing. I didn\u2019t throw those women away, '
        'because they were more likely to have osteoporosis, and dropping them would have lost 45% of the cases. Instead I '
        'filled each gap with the typical answer, learned only from the training women.',
    ]),
    ('Eight models: 5 learn the label, 3 learn the T-score', [
        'Now the models. I didn\u2019t want to pick a favourite in advance, so I set up a competition between eight.',
        '[Point to the top strip.] Every model goes through the same steps: fill the gaps, put every answer on the same scale, '
        'then learn.',
        '[Point left.] Five are classifiers. They learn the yes-or-no label and give each woman a risk score between 0 and 1. '
        'They range from simple logistic regression, which doctors have used for decades, to boosted trees like XGBoost.',
        '[Point right.] The other three are regressors. Instead of yes or no, they predict the woman\u2019s actual T-score. A lower '
        'predicted T-score means higher risk, so I flip the sign.',
        '[Point to the bottom.] All eight get the same women and the same information. The only difference is the answer they '
        'learn from.',
    ]),
    ('Testing on women the model has never seen', [
        'How do you test a model fairly? A model always looks good on the people it learned from, like a student who '
        'memorised the answers. The real test is people it has never seen.',
        '[Point left.] So I used five-fold cross-validation. I split the women into five groups. The model trains on four and is '
        'tested on the fifth, and this repeats until every woman has been tested exactly once.',
        '[Point right.] But I had eight models, and picking the best one using the test results would be a little lucky, like '
        'taking eight practice tests and only reporting your best. So I used nested cross-validation. Inside each training '
        'set, all eight models try out against each other. Only the winner ever meets the locked-away test group.',
        '[Point to the bottom.] I graded everything with AUC: the chance that a woman with the condition gets a higher risk '
        'score than a woman without it. And I compared with OST on exactly the same women, with a statistical test repeated '
        '1,000 times.',
    ]),
    ('Result: the model beats OST for osteoporosis', [
        'So, did it work? [Pause.]',
        '[Point to 0.822.] For osteoporosis, my model scored 0.822. OST scored 0.800. The gain is 0.021, and the 95% confidence '
        'interval, from 0.008 to 0.035, is entirely above zero. [Point to the chart.] My model beats OST for osteoporosis.',
        '[Point to 0.757.] For osteopenia or worse, my model scored 0.757 and OST 0.751. That interval crosses zero, so I can\u2019t '
        'separate the two. For that target, my model is comparable to OST, not better, and I report it that way.',
        'My model also beat weight alone for both targets. My hypothesis was supported for osteoporosis, and the size of the '
        'gain matches what published studies report.',
    ]),
    ('Which model won? Simple T-score models', [
        'Which of the eight won? This was my biggest surprise.',
        '[Point to the bars.] They were incredibly close. All eight were within 0.02 of each other. The fancy boosted trees did '
        'not beat the simple models.',
        '[Point to the table.] And in the nested competition, a model that predicts the T-score won 8 of the 10 rounds. Ridge '
        'regression, a straight-line model, won 6 of them, including 4 of 5 for osteoporosis.',
        'Why? A yes-or-no label throws information away. A woman at minus 2.4 and a woman at plus 1 both count as \u201cno '
        'osteoporosis\u201d. The T-score model learns that minus 2.4 is nearly there. With only 156 osteoporosis cases, that '
        'extra information really matters.',
    ]),
    ('Predicting the T-score: rank it, don\u2019t cut it', [
        'When I showed this to a data scientist, they asked a great question: if you can predict the T-score, why not just '
        'cut it at minus 2.5, like a real scan?',
        'I tested it. [Point to the stats.] The predicted T-score is only moderately accurate. It explains about 30% of the '
        'differences between women and is typically off by 0.7. [Point to the table.] And it plays it safe: women with '
        'osteoporosis really average minus 2.88, but the model predicts minus 1.58. Everyone is pulled toward the middle.',
        '[Point to the pink box.] So cutting at minus 2.5 finds only 3 of 156 cases. [Point to the teal box.] But the order is '
        'still right. If I rank women and flag the lowest 25%, I find 109 of 156. That is exactly what AUC measures. So the '
        'lesson is: use the prediction to rank risk, not as a fake scan.',
    ]),
    ('What drives risk: body weight', [
        'What is the model actually using? [Point to the top of the chart.] By far the biggest factor is body weight. Each '
        'extra 10 kilograms roughly halves the odds of low bone density. A past fracture doubles them.',
        '[Point to the middle box.] When I removed weight and BMI, accuracy fell from 0.758 to 0.590.',
        'So a scale and a birthdate carry most of the signal. That\u2019s why OST is so hard to beat, and why my extra '
        'predictors add a small, but real, gain.',
    ]),
    ('What it means in a clinic', [
        'Numbers like AUC don\u2019t mean much to a doctor, so let\u2019s put this in clinic terms.',
        '[Point to the table.] If both tools order the same number of scans, my model finds 3 to 4 more women with '
        'osteoporosis. For osteopenia, they find about the same.',
        '[Point to the green box.] Here\u2019s an example. A 58-year-old woman weighing 75 kilograms with a past fracture. OST says '
        'she\u2019s fine, because OST only looks at weight and age. My model gives her 64% and says scan.',
        '[Point right.] If a clinic scans every woman at 35% risk or higher, about 75 of every 100 women get a scan, one in four '
        'can skip it, and it still finds 152 of the 156 women with osteoporosis.',
    ]),
    ('Does it work for everyone, and over time?', [
        'A medical tool has to work for everyone. [Point to the chart.] My main model doesn\u2019t use race at all, and it stays '
        'within 0.03 of OST in every racial and ethnic group.',
        '[Point to the top box.] Adding race nudged accuracy up to 0.768, but using race in medical tools is debated, so I kept '
        'it out of my main model.',
        '[Point to the bottom box.] I also tested it over time: trained on 2005 to 2014, tested on 2017 to 2020. Its '
        'percentages held up very well. But I\u2019ll be honest: on those newer years, the model picked for osteopenia did not '
        'beat OST. That tells me it needs testing on new patients before anyone relies on it.',
    ]),
    ('From model to a tool patients can try', [
        'Finally, I wanted this to reach real people. [Point to the screenshots.] I built a web tool where a woman answers '
        'the same 15 questions in plain language and gets her chance of low bone density, with a clear next step. From 35%, '
        'it suggests talking to her doctor about a scan.',
        '[Point to the cards.] It runs offline, nothing she types is sent anywhere, and it says clearly that it is not a diagnosis.',
        '[Point to the pink bar.] It is a prototype. It needs clinician review and outside validation first.',
    ]),
    ('Conclusions and next steps', [
        'So, back to the woman who broke her wrist.',
        '[Point to card 1.] Information from an ordinary visit can identify women with low bone density, across all races. '
        '[Card 2.] My model beats OST for osteoporosis, and is comparable for osteopenia or worse. [Card 3.] And I learned that '
        'simple models can win, and that checking your own data can change your answer.',
        '[Point to the bottom.] It has limits: it isn\u2019t tested in a clinic yet, and there were only 156 osteoporosis cases. '
        'Next, I want to validate it on real clinic patients, find predictors that sharpen the T-score estimate, and get '
        'doctors\u2019 feedback on the tool.',
        'If it holds up, the next woman like her could find out before she falls, not after.',
    ]),
    ('Thank you', [
        'Thank you to [specialist name] for helping me choose the predictors, to [mentors], and to the CDC for making NHANES '
        'public. [Pause.] I\u2019d be happy to answer your questions.',
    ]),
]

WPM = 145
count = lambda paras: sum(len(re.sub(r'\[[^\]]*\]', ' ', p).split()) for p in paras)
words = sum(count(p) for _, p in SCRIPT)
d = new_document('15-Minute Presentation Script',
                 f'Storytelling script for the {len(SCRIPT)}-slide deck (Science_Fair_15min_Slides.pptx): {words} spoken words, '
                 f'about {words / WPM:.1f} minutes at {WPM} words a minute, leaving room for pauses within 15 minutes.')
render(d, [
    ('h1', 'How to use this script'),
    ('b', [
        '**The story arc:** a woman who breaks her wrist (the hook) \u2192 the screening gap \u2192 your question \u2192 the data '
        'journey \u2192 the plot twist (the duplicates) \u2192 the competition \u2192 the result \u2192 the surprises \u2192 what it '
        'means for patients \u2192 back to the woman (the ending).',
        '**Words in [square brackets] are stage directions,** such as where to point or when to pause. Don\u2019t read them aloud.',
        '**Pause after the big numbers:** 0.822 vs 0.800, 3 of 156 vs 109 of 156, and 152 of 156.',
        '**Always name the target:** beats OST for osteoporosis; comparable for osteopenia or worse.',
        '**Make it yours.** Practise until you can tell the story without reading, and change any wording that doesn\u2019t '
        'sound like you. If you have a personal reason for choosing this topic, add one sentence on slide 2.',
        '**Short on time?** Trim slides 13 and 16 first. Keep the honest caveats on slides 10 and 15.',
    ]),
])
for i, (t, paras) in enumerate(SCRIPT):
    w = count(paras)
    secs = round(w / WPM * 60 / 5) * 5
    render(d, [('h2', f'Slide {i + 1}: {t}  (about {secs // 60}:{secs % 60:02d}, {w} words)'),
               ('callout', paras, 'EEF3F6')])
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'Science_Fair_15min_Script.docx')
d.save(out)
print('saved', out, words, 'words', f'{words / WPM:.1f} min')

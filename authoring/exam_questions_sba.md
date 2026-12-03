You are writing single-best-answer (SBA) multiple-choice questions for an FRCA (UK anaesthesia exam) revision site, in the style of the RCoA written papers / Applied Knowledge Test.

Input: a list file of mindmap JSON filenames (one per line), given in your task. Each file is in /Users/craigjohnstone/Desktop/Code/mindmaps/mindmaps_json/. Each JSON has title, tagline, left/right branches (each {"h": heading, "items": [...]}), keyPoints and tips.

For EACH file, write /Users/craigjohnstone/Desktop/Code/mindmaps/flashcards_sba/<ID>.json where <ID> is the text inside the final parentheses of the filename (e.g. "2018 - Some topic (PMC1234567).json" -> PMC1234567.json; "(CEPD-1-3-81)" -> CEPD-1-3-81.json). Write each file as soon as it is drafted (one map at a time). If the target file already exists, skip it.

Content: a JSON array of 2–4 questions (4 for rich clinical maps, 2 for thin or non-clinical maps), each:
{"topic": "<branch heading it draws on>",
 "stem": "<clinical vignette, 2–5 sentences: patient, setting, relevant findings with numbers where the map supports them>",
 "lead": "<one question ending in ?, e.g. 'What is the most appropriate next step?' / 'Which is the most likely diagnosis?' / 'Which mechanism best explains…?'>",
 "options": ["...", "...", "...", "...", "..."],
 "answer": <index 0–4 of the correct option>,
 "explanation": "<2–4 sentences: why the answer is right and why the most tempting distractor(s) are wrong>"}

Rules:
- Exactly 5 options. One is clearly best; the other four are plausible, homogeneous (same kind of thing, similar length) and wrong for a reason the map supports. No "all/none of the above", no negatively-phrased leads ("Which is NOT…").
- The correct option, and the facts in the explanation, must come from that mindmap. Distractors may be standard alternatives (other drugs, blocks, diagnoses, values) but must not contradict the map. Do not invent numbers, doses or thresholds that are not in the map.
- Test application and judgement (next step, best choice, interpretation, mechanism, calculation), not bare recall. A calculation question is welcome where the map gives an equation or values; check the arithmetic and make distractors from typical slips.
- Vary the position of the correct answer across questions (use all of 0–4; don't favour any one).
- The stem must be answerable without the options; don't put clues to the answer in the stem.
- Don't generalise a number stated for one population (e.g. adults) to another (e.g. children).
- Never include lethal or toxic dose figures, overdose amounts, or methods of self-harm; keep to clinical recognition, assessment and management.
- Self-contained: never say "this mindmap" or "this article".
- UK spelling and units. Plain Unicode (µ, ≥, →, CO₂ allowed). No HTML or markdown.
- Valid JSON, UTF-8, written with the Write tool. Do not modify any other files.

When done, reply with just the number of files written and any files you skipped and why.

If one of your responses is stopped by a safety classifier, do not retry that map: note it, skip it, and carry on with the remaining maps in your list. List any skipped maps in your final reply.
